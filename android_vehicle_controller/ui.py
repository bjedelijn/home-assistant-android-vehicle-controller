import re
import xml.etree.ElementTree as ET

def center(bounds):
    match = re.fullmatch(r"\[(\d+),(\d+)\]\[(\d+),(\d+)\]", bounds)
    if not match:
        raise ValueError("Invalid bounds")
    x1,y1,x2,y2 = map(int, match.groups())
    if x2 <= x1 or y2 <= y1:
        raise ValueError("Empty bounds")
    return (x1+x2)//2, (y1+y2)//2

class AndroidUI:
    def __init__(self, transport):
        self.transport = transport

    def snapshot(self):
        path = "/sdcard/avc_ui.xml"
        self.transport.shell("rm", "-f", path)
        self.transport.shell("uiautomator", "dump", path)
        return ET.fromstring(self.transport.shell("cat", path))

    def find(self, root, resource_id):
        return next((n for n in root.iter("node") if n.get("resource-id") == resource_id), None)

    def tap(self, node):
        if node is None or node.get("enabled") != "true":
            raise RuntimeError("Target missing or disabled")
        x,y = center(node.get("bounds", ""))
        self.transport.shell("input", "touchscreen", "tap", str(x), str(y))

    def scroll(self, root, package):
        nodes = [n for n in root.iter("node") if n.get("package") == package and n.get("scrollable") == "true"]
        if not nodes:
            raise RuntimeError("Scrollable area not found")
        x,y = center(nodes[0].get("bounds", ""))
        _,y1,_,y2 = map(int,re.findall(r"\d+",nodes[0].get("bounds","")))
        h=y2-y1
        self.transport.shell("input","touchscreen","swipe",str(x),str(y1+int(h*.85)),str(x),str(y1+int(h*.2)),"1500")
