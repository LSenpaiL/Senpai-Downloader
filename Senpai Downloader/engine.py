"""
Senpai Downloader - engine (no GUI code here).
by LSenpaiL  -  github.com/LSenpaiL
"""
import os, re, sys, json, time, errno, glob, shutil, mimetypes, threading, uuid
from collections import deque
from urllib.parse import urlparse, unquote

import requests
from requests.auth import HTTPBasicAuth, HTTPDigestAuth

from netlinks import Link, SourceAdapter

DATA_DIR = os.path.join(os.path.expanduser("~"), ".senpai_downloader")
STATE_FILE = os.path.join(DATA_DIR, "downloads.json")
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/124.0 Safari/537.36")
MiB = 1024 * 1024
ACTIVE = ("starting", "downloading", "processing")

CATS = {
    "video": (".mp4", ".mkv", ".avi", ".mov", ".wmv", ".flv", ".webm", ".m4v", ".ts", ".mpg", ".mpeg"),
    "audio": (".mp3", ".m4a", ".flac", ".wav", ".aac", ".ogg", ".opus", ".wma"),
    "archive": (".zip", ".rar", ".7z", ".tar", ".gz", ".bz2", ".xz", ".iso", ".cab"),
    "document": (".pdf", ".doc", ".docx", ".xls", ".xlsx", ".ppt", ".pptx", ".txt", ".epub", ".csv", ".rtf"),
    "program": (".exe", ".msi", ".apk", ".dmg", ".deb", ".bat", ".appx"),
    "image": (".jpg", ".jpeg", ".png", ".gif", ".webp", ".bmp", ".svg", ".ico", ".tiff"),
}
CAT_FOLDERS = {"video": "Video", "audio": "Music", "archive": "Archives", "document": "Documents",
               "program": "Programs", "image": "Images", "other": "Other"}


def category_of(name):
    ext = os.path.splitext(name)[1].lower()
    for k, v in CATS.items():
        if ext in v:
            return k
    return "other"


_BAD = re.compile(r'[<>:"/\\|?*\x00-\x1f]')
_RESERVED = {"CON", "PRN", "AUX", "NUL"} | {f"COM{i}" for i in range(1, 10)} | {f"LPT{i}" for i in range(1, 10)}


def safe_name(n, default="download"):
    n = _BAD.sub("_", n or "")
    n = re.sub(r"\s+", " ", n).strip().rstrip(". ")
    if not n:
        n = default
    stem, ext = os.path.splitext(n)
    if stem.upper() in _RESERVED:
        n = "_" + n
    if len(n) > 180:
        stem, ext = os.path.splitext(n)
        n = stem[:180 - len(ext)] + ext
    return n


def name_from_response(headers, url, final_url):
    cd = headers.get("Content-Disposition", "")
    name = ""
    m = re.search(r"filename\*\s*=\s*([^']*)'[^']*'([^;]+)", cd, re.I)
    if m:
        try:
            name = unquote(m.group(2).strip().strip('"'), encoding=(m.group(1) or "utf-8"))
        except Exception:
            name = unquote(m.group(2).strip().strip('"'))
    if not name:
        m = re.search(r'filename\s*=\s*"([^"]+)"', cd, re.I) or re.search(r'filename\s*=\s*([^;]+)', cd, re.I)
        if m:
            name = m.group(1).strip()
            try:
                name = name.encode("latin-1").decode("utf-8")
            except Exception:
                pass
    if not name:
        for u in (final_url, url):
            base = os.path.basename(unquote(urlparse(u).path))
            if base:
                name = base
                break
    name = safe_name(name)
    if not os.path.splitext(name)[1]:
        ct = headers.get("Content-Type", "").split(";")[0].strip()
        ext = mimetypes.guess_extension(ct) if ct and ct != "application/octet-stream" else None
        if ext:
            name += ext
    return name


class Fatal(Exception):
    pass


class Retry(Exception):
    pass


class Limiter:
    def __init__(self):
        self.rate = 0
        self.lock = threading.Lock()
        self.t = time.monotonic()

    def wait(self, n, stopped):
        r = self.rate
        if r <= 0:
            return
        with self.lock:
            now = time.monotonic()
            if self.t < now:
                self.t = now
            self.t += n / r
            delay = self.t - now
        end = time.monotonic() + delay
        while True:
            left = end - time.monotonic()
            if left <= 0 or stopped():
                return
            time.sleep(min(0.1, left))


class Item:
    def __init__(self, **kw):
        g = kw.get
        self.id = g("id") or uuid.uuid4().hex[:12]
        self.kind = g("kind", "http")
        self.url = g("url", "")
        self.name = g("name", "")
        self.dir = g("dir", "")
        self.path = g("path", "")
        self.base = g("base", "")
        self.total = g("total", 0)
        self.state = g("state", "queued")
        self.error = g("error", "")
        self.added = g("added", time.time())
        self.done_at = g("done_at", 0)
        self.conns = g("conns", 0)
        self.user, self.pwd = g("user", ""), g("pwd", "")
        self.etag = g("etag", "")
        self.ranges = g("ranges", True)
        self.digest = g("digest", False)
        self.yt = g("yt")
        self.chunks = [[c[0], c[1], c[2], c[2]] for c in g("chunks", [])]
        # runtime only
        self.want, self.abort, self.fatal, self.force = None, False, "", False
        self.thread, self.single_bytes = None, 0
        self.speed, self.hist = 0.0, deque(maxlen=240)
        self.last_ok, self.last_fail = 0.0, 0.0
        self.pending, self.plock = deque(), threading.Lock()
        self._last, self._lt, self._prev = 0, time.time(), self.state

    def to_dict(self):
        return {"id": self.id, "kind": self.kind, "url": self.url, "name": self.name, "dir": self.dir,
                "path": self.path, "base": self.base, "total": self.total, "state": self.state,
                "error": self.error, "added": self.added, "done_at": self.done_at, "conns": self.conns,
                "user": self.user, "pwd": self.pwd, "etag": self.etag, "ranges": self.ranges,
                "digest": self.digest, "yt": self.yt,
                "chunks": [[c[0], c[1], c[3]] for c in self.chunks]}  # only fsync-safe positions

    def downloaded(self):
        if self.state == "completed":
            return self.total
        if self.chunks:
            return sum(c[2] - c[0] if c[2] <= c[1] else c[1] - c[0] + 1 for c in self.chunks)
        return self.single_bytes

    def is_waiting(self):
        return (self.state in ("starting", "downloading") and self.last_fail > self.last_ok
                and time.time() - self.last_fail < 30)

    def category(self):
        return category_of(self.name or self.path)


def find_ffmpeg(custom=""):
    cands = [custom] if custom else []
    w = shutil.which("ffmpeg")
    if w:
        cands.append(w)
    bases = {getattr(sys, "_MEIPASS", ""), os.path.dirname(os.path.abspath(sys.argv[0])),
             os.path.dirname(sys.executable)}
    for b in bases:
        if b:
            cands += [os.path.join(b, "ffmpeg.exe"), os.path.join(b, "ffmpeg", "ffmpeg.exe"),
                      os.path.join(b, "ffmpeg", "bin", "ffmpeg.exe")]
    for c in cands:
        if c and os.path.isdir(c):
            c = os.path.join(c, "ffmpeg.exe")
        if c and os.path.isfile(c):
            return c
    return None


def make_chunks(total, n):
    cs = max(512 * 1024, min(8 * MiB, total // max(1, n * 3)))
    out, s = [], 0
    while s < total:
        e = min(total - 1, s + cs - 1)
        out.append([s, e, s, s])
        s = e + 1
    return out


def _sparse(f):
    if not sys.platform.startswith("win"):
        return
    try:
        import ctypes, msvcrt
        from ctypes import wintypes
        h = msvcrt.get_osfhandle(f.fileno())
        br = wintypes.DWORD()
        ctypes.windll.kernel32.DeviceIoControl(ctypes.c_void_p(h), 0x000900C4, None, 0, None, 0,
                                               ctypes.byref(br), None)
    except Exception:
        pass


def _oserr(e):
    return "space" if getattr(e, "errno", None) == errno.ENOSPC else "disk|" + str(e)[:80]


class Engine:
    def __init__(self, cfg):
        self.cfg = cfg
        self.limiter = Limiter()
        self.claimed = set()
        self.lock = threading.Lock()
        self.changed = lambda: None
        self.links = []

    # ---- multi-connection (bridge)
    def multi(self):
        return bool(self.cfg.get("multi_on")) and any(l.enabled and l.up for l in self.links)

    def set_links(self, infos, enabled_map):
        """infos: list from netlinks.list_links(); keeps counters of links that already exist."""
        old = {(l.name): l for l in self.links}
        out = []
        for i in infos:
            l = old.get(i["name"]) or Link(i["name"], i["ip"])
            l.ip, l.kind, l.ssid, l.up = i["ip"], i["kind"], i["ssid"], i["up"]
            l.enabled = bool(enabled_map.get(i["name"], True))
            out.append(l)
        self.links = out

    def pick_link(self, idx):
        if not self.cfg.get("multi_on"):
            return None
        act = [l for l in self.links if l.enabled and l.up]
        if not act:
            return None
        good = [l for l in act if l.healthy()] or act
        return good[idx % len(good)]

    def mark_bad(self, link):
        if link is not None:
            link.bad_until = time.time() + 8
            link.fails += 1

    def timeouts(self):
        return (8, 12) if self.multi() else (15, 25)

    def conns_for(self, item):
        return max(1, min(64, int(item.conns or self.cfg.get("conns", 32))))

    def retry_forever(self):
        return bool(self.cfg.get("retry_forever", True))

    def proxies(self):
        p = (self.cfg.get("proxy") or "").strip()
        return {"http": p, "https": p} if p else None

    def auth(self, item):
        if not item.user:
            return None
        return (HTTPDigestAuth if item.digest else HTTPBasicAuth)(item.user, item.pwd)

    def session(self, item, link=None):
        s = requests.Session()
        s.headers.update({"User-Agent": UA, "Accept": "*/*", "Accept-Encoding": "identity"})
        if link is not None:
            ad = SourceAdapter(link.ip, pool_connections=2, pool_maxsize=2)
            s.mount("http://", ad)
            s.mount("https://", ad)
        return s

    def stopped(self, item):
        return item.want is not None or item.abort

    def wait(self, item, secs):
        end = time.time() + secs
        while time.time() < end:
            if self.stopped(item):
                return False
            time.sleep(0.2)
        return not self.stopped(item)

    def rate_per_item(self):
        r = self.limiter.rate
        return int(r) if r > 0 else None

    def target_dir(self, item, cat=None):
        base = item.dir
        if self.cfg.get("categories"):
            base = os.path.join(base, CAT_FOLDERS[cat or category_of(item.name)])
        try:
            os.makedirs(base, exist_ok=True)
        except OSError as e:
            raise Fatal(_oserr(e))
        return base

    def claim(self, item, name):
        base = self.target_dir(item)
        stem, ext = os.path.splitext(name)
        n = 0
        with self.lock:
            while True:
                cand = os.path.join(base, name if n == 0 else f"{stem} ({n}){ext}")
                if (cand.lower() not in self.claimed and not os.path.exists(cand)
                        and not os.path.exists(cand + ".part")):
                    self.claimed.add(cand.lower())
                    return cand
                n += 1

    def claim_base(self, item, title, cat):
        base_dir = self.target_dir(item, cat)
        n = 0
        with self.lock:
            while True:
                b = os.path.join(base_dir, title if n == 0 else f"{title} ({n})")
                if b.lower() not in self.claimed and not glob.glob(glob.escape(b) + ".*"):
                    self.claimed.add(b.lower())
                    return b
                n += 1

    def release(self, key):
        with self.lock:
            self.claimed.discard((key or "").lower())

    def cleanup(self, item):
        try:
            if item.kind == "yt" and item.base:
                for f in glob.glob(glob.escape(item.base) + "*"):
                    if f.endswith((".part", ".ytdl", ".temp")) or re.search(r"\.f\d+\.", f):
                        os.remove(f)
                self.release(item.base)
            elif item.path:
                for f in (item.path + ".part",):
                    if os.path.exists(f):
                        os.remove(f)
                self.release(item.path)
        except OSError:
            pass


def _status_check(code):
    if code in (200, 206):
        return
    if code in (401, 407):
        raise Fatal("login")
    if code in (408, 425, 429) or code >= 500:
        raise Retry(str(code))
    raise Fatal(f"http|{code}")


def probe(item, eng):
    attempt, backoff = 0, 1
    link = None
    while not eng.stopped(item):
        try:
            link = eng.pick_link(attempt)
            s = eng.session(item, link)
            r = s.get(item.url, headers={"Range": "bytes=0-0"}, stream=True, timeout=eng.timeouts(),
                      auth=eng.auth(item), proxies=eng.proxies())
            try:
                code = r.status_code
                if (code == 401 and item.user and not item.digest
                        and "digest" in r.headers.get("WWW-Authenticate", "").lower()):
                    item.digest = True
                    continue
                total, ranges = 0, False
                if code == 206:
                    m = re.search(r"/(\d+)$", r.headers.get("Content-Range", ""))
                    total = int(m.group(1)) if m else 0
                    ranges = total > 0
                elif code == 200:
                    total = int(r.headers.get("Content-Length", 0) or 0)
                elif code != 416:
                    _status_check(code)
                return {"name": name_from_response(r.headers, item.url, r.url), "total": total,
                        "ranges": ranges, "etag": r.headers.get("ETag", "") or r.headers.get("Last-Modified", "")}
            finally:
                r.close()
                s.close()
        except Fatal:
            raise
        except (requests.RequestException, Retry, OSError):
            item.last_fail = time.time()
            eng.mark_bad(link)
            attempt += 1
            if not eng.retry_forever() and attempt >= 8:
                raise Fatal("net")
            if eng.multi() and eng.pick_link(attempt) is not link:
                continue                       # another connection is available: try it right away
            if not eng.wait(item, backoff):
                break
            backoff = min(backoff * 2, 15)
    return None


def prepare(item, eng, info):
    if not item.path:
        item.name = info["name"]
        item.path = eng.claim(item, item.name)
    part = item.path + ".part"
    valid = (bool(item.chunks) and os.path.exists(part) and item.total == info["total"]
             and item.ranges == info["ranges"]
             and (not item.etag or not info["etag"] or item.etag == info["etag"]))
    if valid:
        return
    try:
        if os.path.exists(part):
            os.remove(part)
        item.chunks, item.single_bytes = [], 0
        item.total, item.ranges, item.etag = info["total"], info["ranges"], info["etag"]
        if item.total > 0:
            if shutil.disk_usage(os.path.dirname(item.path)).free < item.total:
                raise Fatal("space")
        if item.ranges and item.total > 0:
            with open(part, "wb") as f:
                _sparse(f)
                f.truncate(item.total)
            item.chunks = make_chunks(item.total, eng.conns_for(item))
        elif item.total > 0:
            item.chunks = [[0, item.total - 1, 0, 0]]
    except OSError as e:
        raise Fatal(_oserr(e))


def _rebind(item, eng, ctx):
    """Keep a worker on a healthy connection; spreads workers evenly over all usable links."""
    want = eng.pick_link(ctx["idx"])
    if want is not ctx["link"]:
        ctx["sess"].close()
        ctx["link"] = want
        ctx["sess"] = eng.session(item, want)


def _fetch(item, eng, ctx, ci, fh):
    ch = item.chunks[ci]
    attempt, backoff = 0, 1

    def sync():
        try:
            fh.flush()
            os.fsync(fh.fileno())
        except OSError as e:
            raise Fatal(_oserr(e))
        ch[3] = ch[2]

    while not eng.stopped(item):
        if ch[2] > ch[1]:
            return True
        _rebind(item, eng, ctx)
        lk = ctx["link"]
        try:
            r = ctx["sess"].get(item.url, headers={"Range": f"bytes={ch[2]}-{ch[1]}"}, stream=True,
                                timeout=eng.timeouts(), auth=eng.auth(item), proxies=eng.proxies())
            try:
                if r.status_code != 206:
                    if r.status_code == 200:
                        raise Fatal("range")
                    _status_check(r.status_code)
                    raise Retry()
                fh.seek(ch[2])
                last, uns = time.time(), 0
                try:
                    for block in r.iter_content(131072):
                        if eng.stopped(item):
                            return False
                        if not block:
                            continue
                        n = min(len(block), ch[1] - ch[2] + 1)
                        try:
                            fh.write(block if n == len(block) else block[:n])
                        except OSError as e:
                            raise Fatal(_oserr(e))
                        ch[2] += n
                        uns += n
                        if lk is not None:
                            lk.bytes += n
                        item.last_ok = time.time()
                        eng.limiter.wait(n, lambda: eng.stopped(item))
                        if uns >= 4 * MiB or time.time() - last > 3:
                            sync()
                            uns, last = 0, time.time()
                        if ch[2] > ch[1]:
                            break
                finally:
                    sync()
                if ch[2] > ch[1]:
                    return True
                raise Retry("short")
            finally:
                r.close()
        except Fatal:
            raise
        except (requests.RequestException, Retry, OSError):
            item.last_fail = time.time()
            eng.mark_bad(lk)
            attempt += 1
            if not eng.retry_forever() and attempt >= 8:
                raise Fatal("net")
            if eng.multi() and eng.pick_link(ctx["idx"]) is not lk:
                continue                       # this link failed: hop to a working one immediately
            if not eng.wait(item, backoff):
                return False
            backoff = min(backoff * 2, 15)
    return False


def _worker(item, eng, idx=0):
    link = eng.pick_link(idx)
    ctx = {"idx": idx, "link": link, "sess": eng.session(item, link)}
    try:
        with open(item.path + ".part", "r+b") as fh:
            while not eng.stopped(item):
                with item.plock:
                    if not item.pending:
                        break
                    ci = item.pending.popleft()
                if not _fetch(item, eng, ctx, ci, fh):
                    with item.plock:
                        item.pending.appendleft(ci)
                    break
    except Fatal as e:
        item.fatal = item.fatal or str(e)
        item.abort = True
    except OSError as e:
        item.fatal = item.fatal or _oserr(e)
        item.abort = True
    finally:
        ctx["sess"].close()


def _multi(item, eng):
    item.pending = deque(i for i, c in enumerate(item.chunks) if c[2] <= c[1])
    n = min(eng.conns_for(item), len(item.pending))
    threads = []
    for i in range(n):
        t = threading.Thread(target=_worker, args=(item, eng, i), daemon=True)
        t.start()
        threads.append(t)
        time.sleep(0.03)
    for t in threads:
        t.join()


def _single(item, eng):
    part = item.path + ".part"
    ch = item.chunks[0] if item.chunks else None
    sess = eng.session(item, eng.pick_link(0))
    attempt, backoff = 0, 1
    try:
        while not eng.stopped(item):
            try:
                r = sess.get(item.url, stream=True, timeout=eng.timeouts(), auth=eng.auth(item),
                             proxies=eng.proxies())
                try:
                    _status_check(r.status_code)
                    got = 0
                    item.single_bytes = 0
                    if ch:
                        ch[2] = 0
                    with open(part, "wb") as fh:
                        for block in r.iter_content(131072):
                            if eng.stopped(item):
                                return
                            try:
                                fh.write(block)
                            except OSError as e:
                                raise Fatal(_oserr(e))
                            got += len(block)
                            item.single_bytes = got
                            if ch:
                                ch[2] = min(got, ch[1])
                            item.last_ok = time.time()
                            eng.limiter.wait(len(block), lambda: eng.stopped(item))
                        fh.flush()
                        os.fsync(fh.fileno())
                    if item.total and got != item.total:
                        raise Retry("short")
                    if not item.total:
                        item.total = got
                    if ch:
                        ch[2] = ch[1] + 1
                    item.single_done = True
                    return
                finally:
                    r.close()
            except Fatal:
                raise
            except (requests.RequestException, Retry, OSError):
                item.last_fail = time.time()
                attempt += 1
                if not eng.retry_forever() and attempt >= 8:
                    raise Fatal("net")
                if not eng.wait(item, backoff):
                    return
                backoff = min(backoff * 2, 15)
    finally:
        sess.close()


def _interrupted(item, eng):
    if item.want == "cancel":
        eng.cleanup(item)
        item.state = "canceled"
    else:
        item.state = "paused"


def run_http(item, eng):
    try:
        item.error, item.fatal, item.single_done = "", "", False
        info = probe(item, eng)
        if info is None:
            return _interrupted(item, eng)
        prepare(item, eng, info)
        item.state = "downloading"
        eng.changed()
        if item.ranges and item.chunks:
            _multi(item, eng)
        else:
            _single(item, eng)
        if item.fatal:
            raise Fatal(item.fatal)
        if eng.stopped(item):
            return _interrupted(item, eng)
        part = item.path + ".part"
        complete = (all(c[2] > c[1] for c in item.chunks) if item.chunks else item.single_done)
        if not complete:
            raise Fatal("net")
        try:
            os.replace(part, item.path)
        except OSError as e:
            raise Fatal(_oserr(e))
        if not item.total:
            item.total = os.path.getsize(item.path)
        item.chunks = []
        item.done_at = time.time()
        item.state = "completed"
    except Fatal as e:
        item.error, item.state = str(e), "error"
    except Exception as e:  # noqa
        item.error, item.state = "other|" + str(e)[:120], "error"
    finally:
        item.speed = 0.0
        eng.changed()


# ------------------------------------------------------------------ yt-dlp
def yt_format(o, ff):
    """Returns (format string, extra yt-dlp options, extension hint)."""
    h = int(o.get("height") or 0)
    hs = f"[height<={h}]" if h else ""
    if o.get("mode") == "audio":
        if not ff:
            return "ba[ext=m4a]/ba/b", {}, ""
        codec = o.get("acodec", "mp3")
        pp = {"key": "FFmpegExtractAudio", "preferredcodec": codec}
        abr = int(o.get("abr") or 0)
        if abr and codec in ("mp3", "m4a", "aac", "opus", "vorbis"):
            pp["preferredquality"] = str(abr)
        return "ba/b", {"postprocessors": [pp]}, {"vorbis": "ogg"}.get(codec, codec)
    if not ff:
        return f"b{hs}[ext=mp4]/b{hs}/b", {}, ""
    c = o.get("container", "mp4")
    if c == "webm":
        f = f"bv*{hs}[ext=webm]+ba[ext=webm]/bv*{hs}+ba/b{hs}"
    elif c == "mp4":
        f = f"bv*{hs}[ext=mp4]+ba[ext=m4a]/bv*{hs}+ba/b{hs}"
    else:
        f = f"bv*{hs}+ba/b{hs}"
    return f, {"merge_output_format": c}, c


_NET_WORDS = ("timed out", "connection", "temporary failure", "network is unreachable", "getaddrinfo",
              "name or service", "remote end closed", "incompleteread", "eof occurred", "reset by peer",
              "unable to download", "urlopen error", "10054", "10060", "10061")


def _clean(msg):
    msg = re.sub(r"\x1b\[[0-9;]*m", "", msg or "")
    return msg.replace("ERROR: ", "").strip()


def auth_opts(cfg):
    """Proxy + login cookies options shared by yt-dlp calls."""
    o = {}
    if cfg.get("proxy"):
        o["proxy"] = cfg["proxy"]
    b = (cfg.get("cookies_browser") or "").strip().lower()
    if b:
        o["cookiesfrombrowser"] = (b,)
    f = (cfg.get("cookies_file") or "").strip()
    if f and os.path.isfile(f):
        o["cookiefile"] = f
    return o


def run_yt(item, eng):
    try:
        import yt_dlp
        from yt_dlp.utils import DownloadCancelled
    except Exception:
        item.error, item.state = "ytdlp", "error"
        return
    o = item.yt or {}
    ff = find_ffmpeg(eng.cfg.get("ffmpeg", ""))
    parts, holder = {}, {}
    try:
        item.error = ""
        fmt, extra, _ext = yt_format(o, ff)
        if not item.base:
            cat = "audio" if o.get("mode") == "audio" else "video"
            item.base = eng.claim_base(item, safe_name(item.name, "video"), cat)
        item.state = "downloading"

        def hook(d):
            if item.want:
                raise DownloadCancelled("stop")
            fn, st = d.get("filename", ""), d.get("status")
            if st == "downloading":
                parts[fn] = (d.get("downloaded_bytes") or 0,
                             d.get("total_bytes") or d.get("total_bytes_estimate") or 0)
                item.last_ok = time.time()
                item.state = "downloading"
            elif st == "finished":
                t = d.get("total_bytes") or d.get("downloaded_bytes") or 0
                parts[fn] = (t, t)
            item.single_bytes = sum(v[0] for v in parts.values())
            item.total = max(sum(v[1] for v in parts.values()), o.get("est", 0) or 0)
            y = holder.get("ydl")
            if y is not None:
                y.params["ratelimit"] = eng.rate_per_item()

        def post(d):
            if d.get("status") == "started":
                item.state = "processing"

        opts = {"outtmpl": item.base + ".%(ext)s", "format": fmt, "quiet": True, "no_warnings": True,
                "noprogress": True, "noplaylist": True, "continuedl": True, "windowsfilenames": True,
                "retries": float("inf"), "fragment_retries": float("inf"), "socket_timeout": 20,
                "concurrent_fragment_downloads": min(16, eng.conns_for(item)),
                "progress_hooks": [hook], "postprocessor_hooks": [post],
                "ratelimit": eng.rate_per_item()}
        opts.update(extra)
        if ff:
            opts["ffmpeg_location"] = ff
        opts.update(auth_opts(eng.cfg))
        lk = eng.pick_link(sum(map(ord, item.id)))
        if lk is not None:
            opts["source_address"] = lk.ip

        while not eng.stopped(item):
            try:
                with yt_dlp.YoutubeDL(opts) as ydl:
                    holder["ydl"] = ydl
                    info = ydl.extract_info(item.url, download=True)
                    rd = (info or {}).get("requested_downloads") or []
                    path = (rd[-1].get("filepath") if rd else None) or ydl.prepare_filename(info)
                if not os.path.isfile(path):
                    c = [f for f in glob.glob(glob.escape(item.base) + ".*")
                         if not f.endswith((".part", ".ytdl"))]
                    if c:
                        path = max(c, key=os.path.getmtime)
                item.path, item.name = path, os.path.basename(path)
                item.total = os.path.getsize(path)
                item.done_at, item.state = time.time(), "completed"
                return
            except Exception as e:  # noqa
                if eng.stopped(item) or isinstance(e, DownloadCancelled):
                    break
                msg = _clean(str(e))
                if any(w in msg.lower() for w in _NET_WORDS) and eng.retry_forever():
                    item.last_fail = time.time()
                    if not eng.wait(item, 5):
                        break
                    continue
                item.error, item.state = "yt|" + msg[:160], "error"
                return
        _interrupted(item, eng)
    except Fatal as e:
        item.error, item.state = str(e), "error"
    except Exception as e:  # noqa
        item.error, item.state = "other|" + str(e)[:120], "error"
    finally:
        item.speed = 0.0
        eng.changed()


# ------------------------------------------------------------------ manager
class Manager:
    def __init__(self, cfg):
        self.cfg = cfg
        self.eng = Engine(cfg)
        self.eng.changed = self.mark
        self.items, self.events = [], deque()
        self.dirty, self.last_save = False, 0.0
        self.queue_running, self.released = True, None
        self.shutdown_when_done, self.session_done = False, 0
        self.gspeed, self.ghist = 0.0, deque(maxlen=240)
        os.makedirs(DATA_DIR, exist_ok=True)
        self.load()

    def mark(self):
        self.dirty = True

    def load(self):
        try:
            with open(STATE_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
        except Exception:
            data = {}
        if isinstance(data, list):          # old / foreign file format
            data = {"items": data}
        if not isinstance(data, dict):
            data = {}
        self.queue_running = bool(data.get("queue_running", True))
        for d in data.get("items", []):
            if not isinstance(d, dict):
                continue
            try:
                it = Item(**d)
            except Exception:
                continue
            if it.state in ACTIVE or it.state == "queued":
                it.state = "queued" if self.cfg.get("resume_start", True) else "paused"
            if it.state == "canceled":
                continue
            it._prev = it.state
            if it.state != "completed":
                key = it.base if it.kind == "yt" else it.path
                if key:
                    self.eng.claimed.add(key.lower())
            self.items.append(it)

    def save(self):
        data = {"queue_running": self.queue_running, "items": [i.to_dict() for i in self.items]}
        try:
            tmp = STATE_FILE + ".tmp"
            with open(tmp, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False)
            os.replace(tmp, STATE_FILE)
        except OSError:
            pass
        self.dirty, self.last_save = False, time.time()

    # ---- adding
    def add_http(self, urls, folder, conns=0, user="", pwd="", start=True):
        out = []
        for u in urls:
            name = safe_name(unquote(os.path.basename(urlparse(u).path)) or "download")
            it = Item(kind="http", url=u, name=name, dir=folder, conns=conns, user=user, pwd=pwd,
                      state="queued" if start else "paused")
            self.items.append(it)
            out.append(it)
        self.mark()
        return out

    def add_yt(self, url, title, folder, opts, start=True):
        it = Item(kind="yt", url=url, name=safe_name(title, "video"), dir=folder, yt=opts,
                  state="queued" if start else "paused")
        self.items.append(it)
        self.mark()
        return it

    # ---- control
    def _launch(self, it):
        it.want, it.abort, it.fatal, it.error = None, False, "", ""
        it.last_ok = it.last_fail = 0.0
        it.state = "starting"
        it._last, it._lt = it.downloaded(), time.time()
        if it.kind == "yt":
            it.single_bytes = 0
        it.thread = threading.Thread(target=run_yt if it.kind == "yt" else run_http,
                                     args=(it, self.eng), daemon=True)
        it.thread.start()

    def pause(self, it):
        if it.state in ACTIVE:
            it.want = "pause"
        elif it.state == "queued":
            it.state = "paused"
        self.mark()

    def resume(self, it):
        if it.state in ("paused", "error"):
            it.state, it.error, it.force = "queued", "", True
            self.mark()

    def cancel(self, it):
        if it.state in ACTIVE:
            it.want = "cancel"
        else:
            self.eng.cleanup(it)
            self.remove(it)

    def remove(self, it, delete_file=False):
        if it.state in ACTIVE:
            return
        if delete_file and it.path and os.path.isfile(it.path):
            try:
                os.remove(it.path)
            except OSError:
                pass
        if it in self.items:
            self.items.remove(it)
        self.mark()

    def pause_all(self):
        for it in self.items:
            self.pause(it)

    def resume_all(self):
        for it in self.items:
            if it.state in ("paused", "error"):
                it.state, it.error = "queued", ""
        self.queue_running = True
        self.mark()

    def clear_completed(self):
        self.items = [i for i in self.items if i.state != "completed"]
        self.mark()

    def move(self, it, mode):
        if it not in self.items:
            return
        i = self.items.index(it)
        self.items.pop(i)
        j = {"up": max(0, i - 1), "down": min(len(self.items), i + 1), "top": 0,
             "bottom": len(self.items)}[mode]
        self.items.insert(j, it)
        self.mark()

    # ---- scheduling
    def queue_allowed(self):
        if not self.queue_running:
            return False
        if self.cfg.get("sched_on"):
            today = time.strftime("%Y-%m-%d")
            if self.released != today:
                if time.strftime("%H:%M") >= self.cfg.get("sched_time", "02:00"):
                    self.released = today
                else:
                    return False
        return True

    def tick(self):
        now = time.time()
        self.eng.limiter.rate = int(self.cfg.get("limit_kbps", 0)) * 1024
        total, any_active = 0.0, False
        for it in list(self.items):
            if it.state == "canceled":
                self.items.remove(it)
                self.events.append(("removed", it))
                self.mark()
                continue
            if it.state in ACTIVE:
                any_active = True
                cur = it.downloaded()
                dt = max(0.05, now - it._lt)
                inst = max(0.0, (cur - it._last) / dt)
                it.speed = inst if it.speed == 0 else it.speed * 0.6 + inst * 0.4
                it._last, it._lt = cur, now
                it.hist.append(it.speed)
                total += it.speed
            else:
                it.speed = 0.0
            if it._prev != it.state:
                if it.state == "completed":
                    self.session_done += 1
                    self.events.append(("done", it))
                elif it.state == "error":
                    self.events.append(("error", it))
                if it.state in ("completed", "error", "paused"):
                    self.mark()
                it._prev = it.state
        self.gspeed = total
        self.ghist.append(total)
        for lk in self.eng.links:
            dt = max(0.05, now - lk._lt)
            inst = max(0.0, (lk.bytes - lk._lb) / dt)
            lk.speed = inst if lk.speed == 0 else lk.speed * 0.6 + inst * 0.4
            lk._lb, lk._lt = lk.bytes, now

        allowed, maxa = self.queue_allowed(), int(self.cfg.get("max_active", 3))
        active = sum(1 for i in self.items if i.state in ACTIVE)
        for it in self.items:
            if it.state != "queued":
                continue
            if it.force:
                it.force = False
                self._launch(it)
                active += 1
            elif allowed and active < maxa:
                self._launch(it)
                active += 1

        if (self.shutdown_when_done and self.session_done > 0 and
                not any(i.state in ACTIVE or i.state == "queued" for i in self.items)):
            self.shutdown_when_done = False
            self.events.append(("shutdown", None))

        if (self.dirty or any_active) and now - self.last_save > 2.0:
            self.save()

    def shutdown(self):
        was_active = [it for it in self.items if it.state in ACTIVE]
        for it in was_active:
            it.want = "pause"
        end = time.time() + 6
        for it in was_active:
            if it.thread is not None:
                it.thread.join(max(0.1, end - time.time()))
        for it in was_active:  # unfinished work continues automatically next launch
            if it.state == "paused":
                it.state = "queued"
        self.save()


# ------------------------------------------------------------------ speed test
def _ubuntu(base):
    return [base + "ls-lR.gz", base + "dists/noble/Contents-amd64.gz", base + "dists/jammy/Contents-amd64.gz"]


# Public Ubuntu mirrors hosted inside Iran (listed on launchpad.net/ubuntu/+archivemirrors).
# Each server has fallback files; the test uses the first one that answers.
SPEED_SERVERS = [
    ("Tegra Host", _ubuntu("https://ir.archive.ubuntu.com/ubuntu/")),
    ("IranServer", _ubuntu("https://mirror.iranserver.com/ubuntu/")),
    ("MobinHost", _ubuntu("https://mirror.mobinhost.com/ubuntu/")),
    ("ParsDev", _ubuntu("https://mirror.parsdev.com/ubuntu/")),
    ("Pardis", _ubuntu("https://mirrors.pardisco.co/ubuntu/")),
    ("Amin IDC", _ubuntu("http://mirror.aminidc.com/ubuntu/")),
    ("Sindad", _ubuntu("https://ir.ubuntu.sindad.cloud/ubuntu/")),
    ("Host Iran", _ubuntu("http://ubuntu.hostiran.ir/ubuntu/")),
    ("LinuxMirrors.ir", _ubuntu("http://linuxmirrors.ir/pub/ubuntu/")),
]


class SpeedTest:
    """Download speed test: parallel streams for N seconds, nothing is written to disk."""

    def __init__(self, mode="auto", custom="", conns=4, seconds=10, ip=None):
        self.mode, self.custom, self.conns, self.seconds, self.ip = mode, custom, max(1, conns), seconds, ip
        self.state, self.error, self.server, self.url, self.ping = "idle", "", "", "", None
        self.bytes, self.speed, self.peak, self.avg, self.elapsed = 0, 0.0, 0.0, 0.0, 0.0
        self.samples = deque(maxlen=400)
        self.stop, self.counts, self.thread = False, [], None

    def start(self):
        self.state = "probing"
        self.thread = threading.Thread(target=self._run, daemon=True)
        self.thread.start()

    def cancel(self):
        self.stop = True

    def _sess(self):
        s = requests.Session()
        s.trust_env = False               # measure the direct connection, not a proxy / VPN env
        s.headers.update({"User-Agent": UA, "Accept-Encoding": "identity"})
        if self.ip:
            ad = SourceAdapter(self.ip, pool_connections=2, pool_maxsize=2)
            s.mount("http://", ad)
            s.mount("https://", ad)
        return s

    def _check(self, url):
        s = self._sess()
        try:
            t = time.time()
            r = s.get(url, headers={"Range": "bytes=0-0"}, stream=True, timeout=(4, 5))
            ping = int((time.time() - t) * 1000)
            try:
                size = 0
                if r.status_code == 206:
                    m = re.search(r"/(\d+)$", r.headers.get("Content-Range", ""))
                    size = int(m.group(1)) if m else 0
                else:
                    size = int(r.headers.get("Content-Length", 0) or 0)
                if r.status_code in (200, 206) and (size == 0 or size > 200 * 1024):
                    return ping
            finally:
                r.close()
        except Exception:
            pass
        finally:
            s.close()
        return None

    def _pick(self):
        if self.mode == "custom":
            return ("Custom", self.custom, self._check(self.custom))
        if self.mode != "auto":
            name, urls = SPEED_SERVERS[int(self.mode)]
            for u in urls:
                p = self._check(u)
                if p is not None:
                    return (name, u, p)
            return None
        found, lock = [], threading.Lock()

        def probe(name, urls):
            for u in urls:
                if self.stop:
                    return
                p = self._check(u)
                if p is not None:
                    with lock:
                        found.append((p, name, u))
                    return

        ths = [threading.Thread(target=probe, args=sv, daemon=True) for sv in SPEED_SERVERS]
        for t in ths:
            t.start()
        end = time.time() + 9
        for t in ths:
            t.join(max(0.1, end - time.time()))
        with lock:
            best = min(found) if found else None
        return (best[1], best[2], best[0]) if best else None

    def _worker(self, i, deadline):
        s = self._sess()
        try:
            while not self.stop and time.time() < deadline:
                try:
                    r = s.get(self.url, stream=True, timeout=(6, 8))
                    try:
                        if r.status_code not in (200, 206):
                            time.sleep(0.5)
                            continue
                        for block in r.iter_content(65536):
                            self.counts[i] += len(block)
                            if self.stop or time.time() >= deadline:
                                break
                    finally:
                        r.close()
                except Exception:
                    time.sleep(0.4)
        finally:
            s.close()

    def _run(self):
        try:
            pick = self._pick()
            if self.stop:
                self.state = "stopped"
                return
            if not pick:
                self.error, self.state = "no_server", "error"
                return
            self.server, self.url, self.ping = pick
            self.counts = [0] * self.conns
            self.state = "running"
            t0 = time.time()
            deadline = t0 + self.seconds
            ths = [threading.Thread(target=self._worker, args=(i, deadline), daemon=True)
                   for i in range(self.conns)]
            for t in ths:
                t.start()
            win = deque([(t0, 0)])
            while time.time() < deadline and not self.stop and any(t.is_alive() for t in ths):
                time.sleep(0.2)
                now, total = time.time(), sum(self.counts)
                win.append((now, total))
                while len(win) > 1 and now - win[0][0] > 1.0:
                    win.popleft()
                dt = now - win[0][0]
                inst = (total - win[0][1]) / dt if dt > 0.05 else 0.0
                self.speed, self.bytes, self.elapsed = inst, total, now - t0
                self.peak = max(self.peak, inst)
                self.samples.append(inst)
            self.stop_workers = True
            for t in ths:
                t.join(timeout=2)
            el = max(0.1, time.time() - t0)
            total = sum(self.counts)
            self.bytes, self.avg, self.elapsed, self.speed = total, total / el, el, 0.0
            if total <= 0 and not self.stop:
                self.error, self.state = "net", "error"
            else:
                self.state = "stopped" if self.stop else "done"
        except Exception:
            self.error, self.state = "net", "error"
