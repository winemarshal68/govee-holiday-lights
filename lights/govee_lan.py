"""Govee LAN control (UDP). Enable "LAN Control" per device in the Govee app.

Discovery: multicast 239.255.255.250:4001, replies on :4002. Commands: unicast to device :4003.
Per-segment streaming uses the undocumented "razer" (DreamView) command.
"""
import base64, json, socket, time

CURTAIN_IP = "192.168.6.221"  # H70B1, found 2026-12-14; re-run discover() if DHCP moves it

_sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)


def discover(wait=4):
    r = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    r.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    r.bind(("", 4002)); r.settimeout(1)
    _sock.sendto(json.dumps({"msg": {"cmd": "scan", "data": {"account_topic": "reserve"}}}).encode(),
                 ("239.255.255.250", 4001))
    found, end = [], time.time() + wait
    while time.time() < end:
        try:
            found.append(json.loads(r.recvfrom(4096)[0])["msg"]["data"])
        except socket.timeout:
            pass
    r.close()
    return found


def send(cmd, data, ip=CURTAIN_IP):
    _sock.sendto(json.dumps({"msg": {"cmd": cmd, "data": data}}).encode(), (ip, 4003))


def color(r, g, b, ip=CURTAIN_IP):
    send("colorwc", {"color": {"r": r, "g": g, "b": b}, "colorTemInKelvin": 0}, ip)


def _pt(body):
    x = 0
    for v in body:
        x ^= v
    return base64.b64encode(bytes(body + [x])).decode()


def stream(on=True, ip=CURTAIN_IP):
    send("razer", {"pt": _pt([0xBB, 0x00, 0x01, 0xB1, 1 if on else 0])}, ip)


def frame(cols, ip=CURTAIN_IP):
    """cols: list of (r, g, b) segments, left to right. Call stream(True) first."""
    body = [0xBB, 0x00, (3 * len(cols) + 2) & 0xFF, 0xB0, 0x00, len(cols)]
    for c in cols:
        body += list(c)
    send("razer", {"pt": _pt(body)}, ip)
