"""Connectivity-only beta. Never launches or operates vehicle apps."""
import json
import os
import re
import subprocess
import time
import urllib.request
import paho.mqtt.client as mqtt

def adb(*args):
    return subprocess.run(["adb", *args], capture_output=True, text=True, timeout=15)

def endpoint(host, port):
    if port:
        return f"{host}:{port}"
    result = adb("mdns", "services")
    for line in result.stdout.splitlines():
        fields = line.split()
        if len(fields) >= 3 and "_adb-tls-connect._tcp" in fields[1] and fields[-1].rsplit(":", 1)[0] == host:
            return fields[-1]
    return None

def connected(host, port):
    target = endpoint(host, port)
    if not target:
        return False
    adb("connect", target)
    return adb("-s", target, "get-state").stdout.strip() == "device"

def main():
    with open("/data/options.json") as f:
        cfg = json.load(f)
    host = cfg["device_host"].strip()
    ident = cfg["device_id"]
    if not host or not re.fullmatch(r"[a-zA-Z0-9_-]+", ident):
        raise ValueError("Configure device_host and a valid device_id")
    request = urllib.request.Request("http://supervisor/services/mqtt", headers={"Authorization": "Bearer " + os.environ["SUPERVISOR_TOKEN"]})
    with urllib.request.urlopen(request, timeout=10) as response:
        broker = json.load(response)["data"]
    base = f"android_vehicle_controller/{ident}"
    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id=f"avc_{ident}")
    client.username_pw_set(broker["username"], broker["password"])
    client.will_set(base + "/availability", "offline", qos=1, retain=True)
    def on_connect(c, userdata, flags, reason, properties):
        if reason.is_failure:
            return
        c.publish(base + "/availability", "online", qos=1, retain=True)
        c.publish(f"homeassistant/binary_sensor/{ident}/adb/config", json.dumps({
            "name": "ADB connected", "unique_id": ident + "_adb",
            "state_topic": base + "/adb", "availability_topic": base + "/availability",
            "device_class": "connectivity", "device": {"identifiers": [ident], "name": "Android Vehicle Controller " + ident}
        }), qos=1, retain=True)
    client.on_connect = on_connect
    client.connect(broker["host"], int(broker["port"]))
    client.loop_start()
    try:
        while True:
            try:
                state = connected(host, cfg.get("device_port") or 0)
            except (OSError, subprocess.TimeoutExpired):
                state = False
            client.publish(base + "/adb", "ON" if state else "OFF", qos=1, retain=True)
            print("ADB connected" if state else "ADB unavailable; check pairing and discovery")
            time.sleep(30)
    finally:
        client.publish(base + "/availability", "offline", qos=1, retain=True).wait_for_publish(timeout=3)
        client.disconnect()
        client.loop_stop()

if __name__ == "__main__":
    main()
