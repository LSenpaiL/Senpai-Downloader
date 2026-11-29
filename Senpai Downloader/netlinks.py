"""
Senpai Downloader - network links (no GUI code here).
Discovers network connections, lets requests bind to one of them, and wraps the
Windows 'netsh wlan' commands used by the Multi-connection page.
by LSenpaiL  -  github.com/LSenpaiL
"""
import os, re, sys, json, socket, subprocess, tempfile, time
from xml.sax.saxutils import escape

from requests.adapters import HTTPAdapter

IS_WIN = sys.platform.startswith("win")
HIDE = ("loopback", "vmware", "virtualbox", "vethernet", "hyper-v", "bluetooth", "wintun", "wireguard",
        "tailscale", "zerotier", "npcap", "teredo", "isatap", "pseudo", "local area connection*",
        "vpn", "tap-", "tun", "docker", "wsl")


class Link:
    """One network connection that downloads can be bound to."""

    def __init__(self, name, ip, kind="other", ssid="", up=True):
        self.name, self.ip, self.kind, self.ssid, self.up = name, ip, kind, ssid, up
        self.enabled = True
        self.bad_until, self.fails = 0.0, 0
        self.bytes, self.speed = 0, 0.0
        self._lb, self._lt = 0, time.time()

    def healthy(self):
        return self.up and self.bad_until < time.time()


class SourceAdapter(HTTPAdapter):
    """requests adapter that makes every connection leave from a given local IP (= one network card)."""

    def __init__(self, ip, **kw):
        self.src_ip = ip
        super().__init__(**kw)

    def init_poolmanager(self, connections, maxsize, block=False, **pool_kwargs):
        pool_kwargs["source_address"] = (self.src_ip, 0)
        super().init_poolmanager(connections, maxsize, block=block, **pool_kwargs)

    def proxy_manager_for(self, proxy, **proxy_kwargs):
        proxy_kwargs["source_address"] = (self.src_ip, 0)
        return super().proxy_manager_for(proxy, **proxy_kwargs)


# ------------------------------------------------------------------ discovery
def _run(cmd, timeout=20):
    kw = {"creationflags": 0x08000000} if IS_WIN else {}
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, errors="ignore", timeout=timeout, **kw)
        return r.returncode == 0, (r.stdout or "") + (r.stderr or "")
    except Exception as e:  # noqa
        return False, str(e)


_CACHE = {"kinds": {}, "ssids": {}}


def _refresh_kinds():
    if not IS_WIN:
        return
    ok, out = _run(["powershell", "-NoProfile", "-NonInteractive", "-Command",
                    "Get-NetAdapter -Physical | Select-Object Name,PhysicalMediaType | ConvertTo-Json -Compress"])
    kinds = {}
    if ok and out.strip():
        try:
            data = json.loads(out)
            for a in (data if isinstance(data, list) else [data]):
                media = str(a.get("PhysicalMediaType", ""))
                kinds[a["Name"]] = "wifi" if "802.11" in media else ("ethernet" if "802.3" in media else "other")
        except Exception:
            pass
    ssids, cur = {}, ""
    ok, out = _run(["netsh", "wlan", "show", "interfaces"])
    if ok:
        for line in out.splitlines():
            m = re.match(r"^\s*Name\s*:\s*(.+?)\s*$", line)
            if m:
                cur = m.group(1)
                continue
            m = re.match(r"^\s*SSID\s*:\s*(.*?)\s*$", line)
            if m and cur:
                ssids[cur] = m.group(1)
    _CACHE["kinds"], _CACHE["ssids"] = kinds, ssids


def list_links(full=True):
    """[{name, ip, kind, ssid, up}] for every physical network connection that has an IPv4 address."""
    try:
        import psutil
    except Exception:
        return []
    if full or not _CACHE["kinds"]:
        _refresh_kinds()
    addrs, stats, out = psutil.net_if_addrs(), psutil.net_if_stats(), []
    for name, lst in addrs.items():
        low = name.lower()
        if any(h in low for h in HIDE):
            continue
        if _CACHE["kinds"] and name not in _CACHE["kinds"]:
            continue
        ips = [a.address for a in lst if a.family == socket.AF_INET and not a.address.startswith(("127.", "169.254."))]
        if not ips:
            continue
        st = stats.get(name)
        kind = _CACHE["kinds"].get(name) or ("wifi" if any(w in low for w in ("wi-fi", "wlan", "wireless")) else "ethernet")
        out.append({"name": name, "ip": ips[0], "kind": kind, "ssid": _CACHE["ssids"].get(name, ""),
                    "up": bool(st and st.isup)})
    return out


def wifi_adapters():
    if not _CACHE["kinds"]:
        _refresh_kinds()
    return [n for n, k in _CACHE["kinds"].items() if k == "wifi"]


# ------------------------------------------------------------------ Wi-Fi (Windows netsh)
def wifi_profiles():
    ok, out = _run(["netsh", "wlan", "show", "profiles"])
    names = []
    for line in out.splitlines():
        m = re.match(r"^\s*(?:All User Profile|User Profile)\s*:\s*(.+?)\s*$", line)
        if m:
            names.append(m.group(1))
    if not names:                       # non-English Windows: take the indented "label : value" lines after the dashes
        seen_dash = False
        for line in out.splitlines():
            if set(line.strip()) == {"-"}:
                seen_dash = True
            elif seen_dash and ":" in line and line.startswith(" "):
                names.append(line.split(":", 1)[1].strip())
    return [n for n in dict.fromkeys(names) if n]


def wifi_scan(adapter):
    ok, out = _run(f'netsh wlan show networks interface="{adapter}"')
    names = []
    for line in out.splitlines():
        m = re.match(r"^\s*SSID\s+\d+\s*:\s*(.*?)\s*$", line)
        if m and m.group(1):
            names.append(m.group(1))
    return list(dict.fromkeys(names))


def wifi_connect(profile, adapter):
    ok, out = _run(f'netsh wlan connect name="{profile}" interface="{adapter}"')
    return ok, out.strip()


def wifi_add_profile(ssid, password, adapter):
    """Creates a WPA2-Personal (or open, if password is empty) profile for this user and connects."""
    s = escape(ssid)
    if password:
        sec = ("<authEncryption><authentication>WPA2PSK</authentication><encryption>AES</encryption>"
               "<useOneX>false</useOneX></authEncryption><sharedKey><keyType>passphrase</keyType>"
               f"<protected>false</protected><keyMaterial>{escape(password)}</keyMaterial></sharedKey>")
    else:
        sec = "<authEncryption><authentication>open</authentication><encryption>none</encryption><useOneX>false</useOneX></authEncryption>"
    xml = ('<?xml version="1.0" encoding="UTF-8"?><WLANProfile xmlns="http://www.microsoft.com/networking/WLAN/profile/v1">'
           f"<name>{s}</name><SSIDConfig><SSID><name>{s}</name></SSID></SSIDConfig><connectionType>ESS</connectionType>"
           f"<connectionMode>auto</connectionMode><MSM><security>{sec}</security></MSM></WLANProfile>")
    fd, path = tempfile.mkstemp(suffix=".xml")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(xml)
        ok, out = _run(f'netsh wlan add profile filename="{path}" interface="{adapter}"')
        if not ok:
            return False, out.strip()
    finally:
        try:
            os.remove(path)               # the password must not stay on disk
        except OSError:
            pass
    return wifi_connect(ssid, adapter)
