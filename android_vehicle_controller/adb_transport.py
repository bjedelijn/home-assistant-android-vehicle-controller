import subprocess
import ipaddress

class ADBTransport:
    def __init__(self, host, port=0):
        self.host = str(ipaddress.IPv4Address(host))
        self.port = int(port)
        self.target = None

    def run(self, *args, stdin=None):
        return subprocess.run(["adb", *args], input=stdin, capture_output=True, text=True, timeout=20)

    def pair(self, port, code):
        if not 1 <= int(port) <= 65535 or len(code) != 6 or not code.isascii() or not code.isdigit():
            raise ValueError("Invalid pairing parameters")
        result = self.run("pair", f"{self.host}:{int(port)}", stdin=code + "\n")
        return result.returncode == 0 and "Successfully paired" in result.stdout

    def connect(self):
        self.target = None
        candidates = [f"{self.host}:{self.port}"] if self.port else []
        if not candidates:
            for line in self.run("mdns", "services").stdout.splitlines():
                fields = line.split()
                if len(fields) >= 3 and "_adb-tls-connect._tcp" in fields[1] and fields[-1].rsplit(":", 1)[0] == self.host:
                    candidates.append(fields[-1])
        for target in candidates:
            self.run("connect", target)
            if self.run("-s", target, "get-state").stdout.strip() == "device":
                self.target = target
                return True
        return False

    def shell(self, *args):
        if not self.target:
            raise RuntimeError("ADB unavailable")
        result = self.run("-s", self.target, "shell", *args)
        if result.returncode:
            raise RuntimeError("ADB shell command failed")
        return result.stdout

    def launch(self, package):
        import re
        if not re.fullmatch(r"[A-Za-z0-9_.]+", package):
            raise ValueError("Invalid package")
        self.shell("monkey", "-p", package, "-c", "android.intent.category.LAUNCHER", "1")
