"""
Senpai Downloader
by LSenpaiL
GitHub: github.com/LSenpaiL   Telegram: t.me/LSenpaiL   Instagram: instagram.com/LSenpaiL

Run:    pip install PySide6 requests yt-dlp    then    python senpai_downloader.py
Files:  engine.py + kit.py + fonts/ must stay next to this file.
"""
import os, re, sys, json, time, subprocess
from urllib.parse import urlparse

from PySide6.QtCore import (Qt, QTimer, QThread, Signal, QUrl, QRectF, QPointF, QLocale, QEvent,
                            QPropertyAnimation, QEasingCurve)
from PySide6.QtGui import (QPainter, QColor, QPen, QPixmap, QDesktopServices, QAction, QShortcut,
                           QKeySequence, QPainterPath)
from PySide6.QtNetwork import QLocalServer, QLocalSocket
from PySide6.QtWidgets import (QApplication, QWidget, QFrame, QVBoxLayout, QHBoxLayout, QGridLayout,
                               QLabel, QPushButton, QScrollArea, QDialog, QLineEdit, QPlainTextEdit,
                               QStackedWidget, QSizeGrip, QSystemTrayIcon, QMenu, QFileDialog)

from kit import *            # theme, strings, icons, widgets
from netlinks import list_links, wifi_adapters, wifi_profiles, wifi_scan, wifi_connect, wifi_add_profile
from engine import Manager, ACTIVE, DATA_DIR, find_ffmpeg, CATS, category_of, SpeedTest, SPEED_SERVERS, auth_opts

IS_WIN = sys.platform.startswith("win")
CONFIG_FILE = os.path.join(DATA_DIR, "config.json")
URL_RE = re.compile(r"https?://[^\s<>\"']+", re.I)
ALL_EXT = tuple(e for v in CATS.values() for e in v)


def default_settings():
    return {"accent": "Sakura", "theme": "dark",
            "lang": "fa" if QLocale.system().name().startswith("fa") else "en",
            "folder": os.path.join(os.path.expanduser("~"), "Downloads"), "ask_loc": True,
            "conns": 32, "max_active": 3, "limit_kbps": 0, "retry_forever": True, "categories": False,
            "sched_on": False, "sched_time": "02:00", "resume_start": True, "startup": False,
            "start_min": False, "close_tray": True, "notify": True, "clip": False, "proxy": "", "ffmpeg": "",
            "cookies_browser": "", "cookies_file": "", "multi_on": False, "multi_links": {},
            "anim_bg": True, "st_server": "auto", "st_custom": "", "st_secs": 10, "st_conns": 4}


def load_settings():
    cfg = default_settings()
    try:
        with open(CONFIG_FILE, "r", encoding="utf-8") as f:
            saved = json.load(f)
        if isinstance(saved, dict):
            cfg.update(saved)
    except Exception:
        pass
    return cfg


def save_settings(cfg):
    try:
        os.makedirs(DATA_DIR, exist_ok=True)
        with open(CONFIG_FILE, "w", encoding="utf-8") as f:
            json.dump(cfg, f, indent=2, ensure_ascii=False)
    except OSError:
        pass


def extract_urls(text):
    out = []
    for u in URL_RE.findall(text or ""):
        u = u.rstrip(").,;]}>")
        if u not in out:
            out.append(u)
    return out


def set_startup(on):
    if not IS_WIN:
        return
    try:
        import winreg
        k = winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Run",
                           0, winreg.KEY_SET_VALUE)
        if on:
            if getattr(sys, "frozen", False):
                cmd = f'"{sys.executable}" --minimized'
            else:
                py = sys.executable.replace("python.exe", "pythonw.exe")
                cmd = f'"{py}" "{os.path.abspath(sys.argv[0])}" --minimized'
            winreg.SetValueEx(k, "SenpaiDownloader", 0, winreg.REG_SZ, cmd)
        else:
            try:
                winreg.DeleteValue(k, "SenpaiDownloader")
            except FileNotFoundError:
                pass
        winreg.CloseKey(k)
    except Exception:
        pass


class Job(QThread):
    done = Signal(object)

    def __init__(self, fn):
        super().__init__()
        self.fn = fn

    def run(self):
        try:
            r = self.fn()
        except Exception as e:  # noqa
            r = e
        self.done.emit(r)


# ================================================================ small widgets
class Glyph(QWidget):
    def __init__(self, kind, size=46, color=None):
        super().__init__()
        self.kind, self.color = kind, color
        self.setFixedSize(size, size)

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        w = self.width()
        col = QColor(self.color or P["a1"])
        t = QColor(col)
        t.setAlpha(40)
        p.setPen(Qt.NoPen); p.setBrush(t)
        p.drawRoundedRect(QRectF(0, 0, w, w), w * 0.3, w * 0.3)
        p.translate(w / 2, w / 2)
        p.scale(w * 0.5 / 24.0, w * 0.5 / 24.0)
        p.translate(-12, -12)
        draw_icon(p, self.kind, col)


class Thumb(QWidget):
    def __init__(self):
        super().__init__()
        self.pm = None
        self.setFixedSize(176, 99)

    def set_bytes(self, data):
        pm = QPixmap()
        self.pm = pm.scaled(176, 99, Qt.KeepAspectRatioByExpanding, Qt.SmoothTransformation) \
            if data and pm.loadFromData(data) else None
        self.update()

    def clear(self):
        self.pm = None
        self.update()

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        path = QPainterPath()
        path.addRoundedRect(QRectF(0, 0, self.width(), self.height()), 14, 14)
        p.setClipPath(path)
        p.fillPath(path, QColor(P["surface2"]))
        if self.pm:
            p.drawPixmap(int((self.width() - self.pm.width()) / 2), int((self.height() - self.pm.height()) / 2), self.pm)
        else:
            p.translate(self.width() / 2 - 14, self.height() / 2 - 14)
            p.scale(28 / 24.0, 28 / 24.0)
            draw_icon(p, "youtube", QColor(P["muted"]))


def card(layout_cls=QVBoxLayout, margins=(18, 16, 18, 16), spacing=12):
    f = QFrame()
    f.setObjectName("card")
    lay = layout_cls(f)
    lay.setContentsMargins(*margins)
    lay.setSpacing(spacing)
    return f, lay


def empty_state(icon):
    """Icon + title + hint with comfortable spacing. Returns (widget, title_label, hint_label)."""
    w = QWidget()
    l = QVBoxLayout(w)
    l.setAlignment(Qt.AlignCenter)
    l.setContentsMargins(24, 48, 24, 48)
    l.setSpacing(0)
    l.addWidget(Glyph(icon, 84), 0, Qt.AlignHCenter)
    l.addSpacing(26)
    t, s = QLabel(), QLabel()
    t.setObjectName("h1")
    s.setObjectName("muted")
    s.setWordWrap(True)
    for x in (t, s):
        x.setAlignment(Qt.AlignCenter)
    l.addWidget(t)
    l.addSpacing(10)
    l.addWidget(s)
    return w, t, s


# ================================================================ dialogs
class AddDialog(Sheet):
    def __init__(self, win, text=""):
        super().__init__(win, 540)
        self.win = win
        cfg = win.cfg
        h = QLabel(tr("new_dl"))
        h.setObjectName("h1")
        self.body.addWidget(h)
        self.edit = QPlainTextEdit()
        self.edit.setPlaceholderText(tr("add_links"))
        self.edit.setFixedHeight(124)
        self.edit.setPlainText(text)
        self.edit.textChanged.connect(self.upd)
        self.body.addWidget(self.edit)
        self.count = QLabel()
        self.count.setObjectName("small")
        self.body.addWidget(self.count)

        cap = QLabel(tr("save_to"))
        cap.setObjectName("muted")
        self.body.addWidget(cap)
        row = QHBoxLayout()
        self.folder = QLineEdit(cfg["folder"])
        pick = IconButton("folder", 40, tip=tr("browse"))
        pick.clicked.connect(self.browse)
        row.addWidget(self.folder, 1)
        row.addWidget(pick)
        self.body.addLayout(row)

        self.t_rem = self._toggle("remember", not cfg["ask_loc"])
        self.t_login = self._toggle("login_req", False)
        self.login_box = QWidget()
        lb = QHBoxLayout(self.login_box)
        lb.setContentsMargins(0, 0, 0, 0)
        self.user = QLineEdit()
        self.user.setPlaceholderText(tr("user"))
        self.pwd = QLineEdit()
        self.pwd.setPlaceholderText(tr("pwd"))
        self.pwd.setEchoMode(QLineEdit.Password)
        lb.addWidget(self.user)
        lb.addWidget(self.pwd)
        self.login_box.setVisible(False)
        self.t_login.toggled.connect(self.login_box.setVisible)
        self.body.addWidget(self.login_box)

        r = QHBoxLayout()
        r.addWidget(QLabel(tr("conns")), 1)
        self.conns = Stepper(1, 64, int(cfg["conns"]), 1, 118)
        r.addWidget(self.conns)
        self.body.addLayout(r)
        self.t_start = self._toggle("start_now", True)
        self.err = QLabel("")
        self.err.setObjectName("err")
        self.body.addWidget(self.err)
        self.buttons("add", self.accept_check)
        self.upd()

    def _toggle(self, key, val):
        r = QHBoxLayout()
        l = QLabel(tr(key))
        l.setWordWrap(True)
        t = Toggle(val)
        r.addWidget(l, 1)
        r.addWidget(t)
        self.body.addLayout(r)
        return t

    def upd(self):
        self.count.setText(tr("links_n", n=len(extract_urls(self.edit.toPlainText()))))

    def browse(self):
        d = QFileDialog.getExistingDirectory(self, tr("save_to"), self.folder.text() or os.path.expanduser("~"))
        if d:
            self.folder.setText(d)

    def accept_check(self):
        self.urls = extract_urls(self.edit.toPlainText())
        if not self.urls:
            self.err.setText(tr("no_links"))
            return
        f = self.folder.text().strip()
        try:
            os.makedirs(f, exist_ok=True)
        except OSError:
            f = ""
        if not f or not os.path.isdir(f):
            self.err.setText(tr("bad_folder"))
            return
        self.folder_path = f
        self.accept()


class Notice(Sheet):
    def __init__(self, parent, title, text, icon="globe"):
        super().__init__(parent, 400)
        row = QHBoxLayout()
        row.setSpacing(14)
        row.addWidget(Glyph(icon, 52), 0, Qt.AlignTop)
        col = QVBoxLayout()
        t = QLabel(title)
        t.setObjectName("h1")
        s = QLabel(text)
        s.setWordWrap(True)
        s.setObjectName("muted")
        col.addWidget(t)
        col.addWidget(s)
        row.addLayout(col, 1)
        self.body.addLayout(row)
        self.buttons("vpn_ok", self.accept, cancel=False)


class ChartDialog(Sheet):
    def __init__(self, win, item=None, hist=None, title=None, speed_fn=None):
        super().__init__(win, 560)
        self.win, self.item, self.speed_fn = win, item, speed_fn
        t = QLabel(title or (item.name if item else tr("c_all")))
        t.setObjectName("h2")
        t.setWordWrap(True)
        self.body.addWidget(t)
        self.now = QLabel()
        self.now.setObjectName("h1")
        self.now.setLayoutDirection(Qt.LeftToRight)
        self.body.addWidget(self.now)
        self.chart = SpeedChart(hist or (lambda: (item.hist if item else win.mgr.ghist)))
        self.body.addWidget(self.chart)
        self.buttons("ok", self.accept, cancel=False)
        self.tm = QTimer(self)
        self.tm.timeout.connect(self.upd)
        self.tm.start(500)
        self.upd()

    def upd(self):
        sp = self.speed_fn() if self.speed_fn else (self.item.speed if self.item else self.win.mgr.gspeed)
        self.now.setText(num(fmt_speed(sp)) if sp > 0 else "0 B/s")


class ShutdownDialog(Sheet):
    def __init__(self, win):
        super().__init__(win, 420)
        self.left = 30
        t = QLabel(tr("sd_title"))
        t.setObjectName("h1")
        self.lab = QLabel()
        self.lab.setWordWrap(True)
        self.lab.setObjectName("muted")
        self.body.addWidget(t)
        self.body.addWidget(self.lab)
        c = QPushButton(tr("cancel"))
        c.setObjectName("primary")
        c.clicked.connect(self.reject)
        self.body.addWidget(c)
        self.tm = QTimer(self)
        self.tm.timeout.connect(self.step)
        self.tm.start(1000)
        self.step(first=True)

    def step(self, first=False):
        if not first:
            self.left -= 1
        self.lab.setText(tr("sd_text", s=self.left))
        if self.left <= 0:
            self.tm.stop()
            self.accept()


# ================================================================ downloads page
class DownloadRow(QFrame):
    def __init__(self, win, item):
        super().__init__()
        self.win, self.item, self._sig = win, item, None
        self.setObjectName("row")
        lay = QHBoxLayout(self)
        lay.setContentsMargins(14, 12, 12, 12)
        lay.setSpacing(14)
        self.tile = FileTile(46)
        lay.addWidget(self.tile)
        mid = QVBoxLayout()
        mid.setSpacing(7)
        self.name = ElidedLabel()
        self.bar = ProgressBar()
        meta = QHBoxLayout()
        meta.setSpacing(10)
        self.state = QLabel()
        self.state.setObjectName("muted")
        self.size = QLabel()
        self.size.setObjectName("muted")
        self.size.setLayoutDirection(Qt.LeftToRight)
        self.eta = QLabel()
        self.eta.setObjectName("muted")
        meta.addWidget(self.state)
        meta.addWidget(self.size)
        meta.addStretch()
        meta.addWidget(self.eta)
        mid.addWidget(self.name)
        mid.addWidget(self.bar)
        mid.addLayout(meta)
        lay.addLayout(mid, 1)
        self.speed = ClickLabel()
        self.speed.setObjectName("name")
        self.speed.setFixedWidth(100)
        self.speed.setLayoutDirection(Qt.LeftToRight)
        self.speed.setAlignment(Qt.AlignCenter)
        self.speed.clicked.connect(lambda: win.open_chart(self.item))
        lay.addWidget(self.speed)
        self.b1, self.b2, self.b3 = IconButton("pause", 34), IconButton("close", 34, danger=True), IconButton("trash", 34, danger=True)
        for b, fn in ((self.b1, self.on1), (self.b2, self.on2), (self.b3, self.on3)):
            b.clicked.connect(fn)
            lay.addWidget(b)
        self.refresh(True)

    def on1(self):
        it, m = self.item, self.win.mgr
        if it.state in ACTIVE:
            m.pause(it)
        elif it.state in ("paused", "error", "queued"):
            m.resume(it)
        elif it.state == "completed":
            self.win.open_file(it)

    def on2(self):
        it = self.item
        if it.state == "completed":
            self.win.open_folder(it)
        else:
            self.win.mgr.cancel(it)

    def on3(self):
        self.win.mgr.remove(self.item)

    def mouseDoubleClickEvent(self, e):
        if self.item.state == "completed":
            self.win.open_file(self.item)

    def contextMenuEvent(self, e):
        it, m = self.item, self.win.mgr
        menu = QMenu(self)
        if it.state == "completed":
            menu.addAction(tr("a_open"), lambda: self.win.open_file(it))
        if it.path:
            menu.addAction(tr("a_folder"), lambda: self.win.open_folder(it))
        menu.addAction(tr("a_copy"), lambda: QApplication.clipboard().setText(it.url))
        menu.addSeparator()
        if it.state in ACTIVE:
            menu.addAction(tr("a_pause"), lambda: m.pause(it))
        elif it.state in ("paused", "error", "queued"):
            menu.addAction(tr("a_resume"), lambda: m.resume(it))
        if it.state != "completed":
            menu.addAction(tr("a_cancel"), lambda: m.cancel(it))
        else:
            menu.addAction(tr("a_remove"), lambda: m.remove(it))
            menu.addAction(tr("a_delete"), lambda: m.remove(it, delete_file=True))
        menu.exec(e.globalPos())

    def refresh(self, force=False):
        it, st = self.item, self.item.state
        if it.kind == "yt":
            cat = "audio" if (it.yt or {}).get("mode") == "audio" else "video"
        else:
            cat = it.category()
        self.tile.set_cat(cat)
        self.name.setFont(ui_font(13, True))
        self.name.setText(it.name or it.url)
        done, total = it.downloaded(), it.total
        waiting = it.is_waiting()
        if st == "error":
            text, col = err_text(it.error), P["bad"]
        elif waiting:
            text, col = tr("st_waiting"), P["warn"]
        else:
            text, col = {"starting": (tr("st_starting"), P["muted"]), "downloading": (tr("st_downloading"), P["a1"]),
                         "processing": (tr("st_processing"), P["a1"]), "paused": (tr("st_paused"), P["muted"]),
                         "queued": (tr("st_queued"), P["muted"]), "completed": (tr("st_completed"), P["ok"])}.get(st, ("", P["muted"]))
        sig = (text, col, st, is_fa(), P["mode"])
        if force or sig != self._sig:
            self._sig = sig
            self.state.setText(text)
            self.state.setStyleSheet(f"color:{col}; font-size:12px; font-weight:700;")
            if st == "completed":
                self.b1.set_kind("open"); self.b1.setToolTip(tr("a_open"))
                self.b2.set_kind("folder"); self.b2.danger = False; self.b2.setToolTip(tr("a_folder"))
                self.b3.setVisible(True); self.b3.setToolTip(tr("a_remove"))
            else:
                self.b1.set_kind("pause" if st in ACTIVE else "play")
                self.b1.setToolTip(tr("a_pause") if st in ACTIVE else tr("a_resume"))
                self.b2.set_kind("close"); self.b2.danger = True; self.b2.setToolTip(tr("a_cancel"))
                self.b3.setVisible(False)
            self.speed.setToolTip(tr("a_chart"))
        if st == "completed":
            self.size.setText(num(fmt_size(total)))
            self.bar.set(1.0, P["ok"])
            self.eta.setText("")
            self.speed.setText("")
        else:
            self.size.setText(num(f"{fmt_size(done)} / {fmt_size(total)}" if total else fmt_size(done)))
            frac = (done / total) if total else 0.0
            col_bar = P["bad"] if st == "error" else (P["muted"] if st in ("paused", "queued") else None)
            self.bar.set(frac, col_bar, indet=(st in ("downloading", "starting") and not total and not waiting))
            if st == "downloading" and it.speed > 1 and total:
                self.eta.setText(f"{num(fmt_eta((total - done) / it.speed))} {tr('left')}")
            else:
                self.eta.setText("")
            self.speed.setText(num(fmt_speed(it.speed)) if it.speed > 1 else "")


class DownloadsPage(QWidget):
    def __init__(self, win):
        super().__init__()
        self.win, self.rows, self._ids, self._booted = win, {}, None, False
        v = QVBoxLayout(self)
        v.setContentsMargins(0, 0, 0, 0)
        v.setSpacing(12)
        top = QHBoxLayout()
        top.setSpacing(10)
        self.search = QLineEdit()
        self.search.textChanged.connect(lambda _: self.sync())
        self.btn_new = QPushButton()
        self.btn_new.setObjectName("primary")
        self.btn_new.setCursor(Qt.PointingHandCursor)
        self.btn_new.clicked.connect(lambda: win.new_download())
        top.addWidget(self.search, 1)
        top.addWidget(self.btn_new)
        v.addLayout(top)
        bar = QHBoxLayout()
        bar.setSpacing(6)
        self.seg = Segmented(["", "", "", ""])
        self.seg.changed.connect(lambda _: self.sync())
        bar.addWidget(self.seg)
        bar.addStretch()
        self.b_start = IconButton("play", 34)
        self.b_pause = IconButton("pause", 34)
        self.b_clear = IconButton("trash", 34, danger=True)
        self.b_start.clicked.connect(win.mgr.resume_all)
        self.b_pause.clicked.connect(win.mgr.pause_all)
        self.b_clear.clicked.connect(win.mgr.clear_completed)
        for b in (self.b_start, self.b_pause, self.b_clear):
            bar.addWidget(b)
        v.addLayout(bar)
        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        holder = QWidget()
        self.vl = QVBoxLayout(holder)
        self.vl.setContentsMargins(0, 0, 6, 0)
        self.vl.setSpacing(10)
        self.empty, self.e1, self.e2 = empty_state("download")
        self.vl.addWidget(self.empty)
        self.vl.addStretch()
        self.scroll.setWidget(holder)
        v.addWidget(self.scroll, 1)
        self.retranslate()

    def retranslate(self):
        self.search.setPlaceholderText(tr("search"))
        self.btn_new.setText("  " + tr("new_dl"))
        self.seg.set_labels([tr("f_all"), tr("f_active"), tr("f_queued"), tr("f_done")])
        self.b_start.setToolTip(tr("start_all"))
        self.b_pause.setToolTip(tr("pause_all"))
        self.b_clear.setToolTip(tr("clear_done"))
        self.e1.setText(tr("empty_t"))
        self.e2.setText(tr("empty_s"))
        for r in self.rows.values():
            r.refresh(True)

    def match(self, it):
        f = self.seg.index()
        if f == 1 and it.state not in ACTIVE:
            return False
        if f == 2 and it.state not in ("queued", "paused", "error"):
            return False
        if f == 3 and it.state != "completed":
            return False
        q = self.search.text().strip().lower()
        return not q or q in (it.name or "").lower() or q in it.url.lower()

    def sync(self):
        items = self.win.mgr.items
        ids = [i.id for i in items]
        if ids != self._ids:
            for k in list(self.rows):
                if k not in ids:
                    r = self.rows.pop(k)
                    r.setParent(None)
                    r.deleteLater()
            for it in items:
                if it.id not in self.rows:
                    self.rows[it.id] = DownloadRow(self.win, it)
                    if self._booted:
                        fade_in(self.rows[it.id], 280)
            for r in self.rows.values():
                self.vl.removeWidget(r)
            for i, it in enumerate(reversed(items)):
                self.vl.insertWidget(i, self.rows[it.id])
            self._ids = ids
        shown = 0
        for it in items:
            r = self.rows[it.id]
            ok = self.match(it)
            r.setVisible(ok)
            if ok:
                shown += 1
                r.refresh()
        self.empty.setVisible(shown == 0)
        self._booted = True


# ================================================================ queue page
class QueueRow(QFrame):
    def __init__(self, win, item, idx):
        super().__init__()
        self.item = item
        self.setObjectName("inner")
        lay = QHBoxLayout(self)
        lay.setContentsMargins(12, 8, 8, 8)
        lay.setSpacing(6)
        self.idx = QLabel(num(idx))
        self.idx.setObjectName("small")
        self.idx.setFixedWidth(24)
        self.name = ElidedLabel(item.name or item.url)
        self.name.setFont(ui_font(12, True))
        self.state = QLabel()
        self.state.setObjectName("small")
        lay.addWidget(self.idx)
        lay.addWidget(self.name, 1)
        lay.addWidget(self.state)
        for kind, mode, key in (("top", "top", "m_top"), ("up", "up", "m_up"), ("down", "down", "m_down"), ("bottom", "bottom", "m_bottom")):
            b = IconButton(kind, 28, tip=tr(key))
            b.clicked.connect(lambda _=False, m=mode: win.mgr.move(self.item, m))
            lay.addWidget(b)
        x = IconButton("close", 28, danger=True, tip=tr("a_cancel"))
        x.clicked.connect(lambda: win.mgr.cancel(self.item))
        lay.addWidget(x)
        self.refresh()

    def refresh(self):
        st = self.item.state
        self.state.setText({"queued": tr("st_queued"), "paused": tr("st_paused"), "error": tr("st_error"),
                            "starting": tr("st_starting"), "downloading": tr("st_downloading"),
                            "processing": tr("st_processing")}.get(st, ""))


class QueuePage(QWidget):
    def __init__(self, win):
        super().__init__()
        self.win, self._sig, self.lab = win, None, {}
        cfg, mgr = win.cfg, win.mgr
        root = QHBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(16)

        left, ol = card()
        left.setFixedWidth(318)
        self.t_ctrl = QLabel()
        self.t_ctrl.setObjectName("h2")
        ol.addWidget(self.t_ctrl)

        def row(key, ctrl):
            h = QHBoxLayout()
            l = QLabel()
            l.setWordWrap(True)
            self.lab[key] = l
            h.addWidget(l, 1)
            h.addWidget(ctrl)
            ol.addLayout(h)

        self.tg_run = Toggle(mgr.queue_running)
        self.tg_run.toggled.connect(self.set_run)
        row("q_run", self.tg_run)
        self.st_max = Stepper(1, 10, int(cfg["max_active"]), 1, 118)
        self.st_max.changed.connect(lambda v: self.put("max_active", v))
        row("q_max", self.st_max)
        self.st_conns = Stepper(1, 64, int(cfg["conns"]), 1, 118)
        self.st_conns.changed.connect(lambda v: self.put("conns", v))
        row("q_conns", self.st_conns)

        h = QHBoxLayout()
        l = QLabel()
        self.lab["q_limit"] = l
        h.addWidget(l, 1)
        self.unit = Segmented(["KB/s", "MB/s"])
        self.unit.changed.connect(self.unit_changed)
        h.addWidget(self.unit)
        ol.addLayout(h)
        self.st_limit = Stepper(0, 999999, 0, 100, 150, fmt=lambda v: tr("unlimited") if v == 0 else num(v))
        self.st_limit.changed.connect(self.limit_changed)
        ol.addWidget(self.st_limit, 0, Qt.AlignLeft if not is_fa() else Qt.AlignRight)

        self.tg_sched = Toggle(bool(cfg["sched_on"]))
        self.tg_sched.toggled.connect(self.sched_toggled)
        row("q_sched", self.tg_sched)
        self.time_box = QWidget()
        tb = QHBoxLayout(self.time_box)
        tb.setContentsMargins(0, 0, 0, 0)
        hh, mm = (cfg["sched_time"].split(":") + ["0"])[:2]
        self.st_h = Stepper(0, 23, int(hh), 1, 104, fmt=lambda v: num(f"{v:02d}"))
        self.st_m = Stepper(0, 59, int(mm), 5, 104, fmt=lambda v: num(f"{v:02d}"))
        self.st_h.changed.connect(self.time_changed)
        self.st_m.changed.connect(self.time_changed)
        tb.addWidget(self.st_h)
        tb.addWidget(QLabel(":"))
        tb.addWidget(self.st_m)
        tb.addStretch()
        self.time_box.setVisible(bool(cfg["sched_on"]))
        ol.addWidget(self.time_box)

        self.tg_shut = Toggle(False)
        self.tg_shut.toggled.connect(lambda v: setattr(mgr, "shutdown_when_done", v))
        row("q_shut", self.tg_shut)
        self.tg_retry = Toggle(bool(cfg["retry_forever"]))
        self.tg_retry.toggled.connect(lambda v: self.put("retry_forever", v))
        row("q_retry", self.tg_retry)
        self.tg_cat = Toggle(bool(cfg["categories"]))
        self.tg_cat.toggled.connect(lambda v: self.put("categories", v))
        row("q_cat", self.tg_cat)
        ol.addStretch()
        root.addWidget(left)

        right, rl = card()
        head = QHBoxLayout()
        self.t_list = QLabel()
        self.t_list.setObjectName("h2")
        head.addWidget(self.t_list)
        head.addStretch()
        self.b_start = IconButton("play", 34)
        self.b_pause = IconButton("pause", 34)
        self.b_start.clicked.connect(self.start_all)
        self.b_pause.clicked.connect(mgr.pause_all)
        head.addWidget(self.b_start)
        head.addWidget(self.b_pause)
        rl.addLayout(head)
        sc = QScrollArea()
        sc.setWidgetResizable(True)
        sc.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        holder = QWidget()
        self.vl = QVBoxLayout(holder)
        self.vl.setContentsMargins(0, 0, 6, 0)
        self.vl.setSpacing(6)
        self.none, self.n1, self.n2 = empty_state("queue")
        self.vl.addWidget(self.none)
        self.vl.addStretch()
        sc.setWidget(holder)
        rl.addWidget(sc, 1)
        root.addWidget(right, 1)
        self.rows = []
        kb = int(cfg["limit_kbps"])
        if kb and kb % 1024 == 0:
            self.unit.set_index(1)
            self.st_limit.step = 1
            self.st_limit.set_value(kb // 1024)
        else:
            self.st_limit.set_value(kb)
        self.retranslate()

    def put(self, key, v):
        self.win.cfg[key] = v
        save_settings(self.win.cfg)

    def set_run(self, v):
        self.win.mgr.queue_running = v
        self.win.mgr.mark()

    def start_all(self):
        self.win.mgr.resume_all()
        self.tg_run.setChecked(True)

    def unit_changed(self, i):
        kb = int(self.win.cfg["limit_kbps"])
        self.st_limit.step = 1 if i == 1 else 100
        self.st_limit.set_value(round(kb / 1024) if i == 1 else kb)
        self.limit_changed(self.st_limit.val)

    def limit_changed(self, v):
        self.put("limit_kbps", v * (1024 if self.unit.index() == 1 else 1))

    def sched_toggled(self, v):
        self.put("sched_on", v)
        self.time_box.setVisible(v)
        self.win.mgr.released = None

    def time_changed(self, _):
        self.put("sched_time", f"{self.st_h.val:02d}:{self.st_m.val:02d}")
        self.win.mgr.released = None

    def retranslate(self):
        self.t_ctrl.setText(tr("q_ctrl"))
        self.t_list.setText(tr("q_list"))
        for k, l in self.lab.items():
            l.setText(tr(k))
        self.n1.setText(tr("q_empty"))
        self.n2.setText(tr("empty_s"))
        self.b_start.setToolTip(tr("start_all"))
        self.b_pause.setToolTip(tr("pause_all"))
        self.st_limit._show()
        self.st_h._show()
        self.st_m._show()
        self._sig = None

    def sync(self):
        items = [i for i in self.win.mgr.items if i.state != "completed"]
        sig = [(i.id, i.state) for i in items]
        if sig != self._sig:
            for r in self.rows:
                r.setParent(None)
                r.deleteLater()
            self.rows = []
            for n, it in enumerate(items, 1):
                r = QueueRow(self.win, it, n)
                self.rows.append(r)
                self.vl.insertWidget(n - 1, r)
            self.none.setVisible(not items)
            self._sig = sig


# ================================================================ speed test page
class SpeedTestPage(QWidget):
    def __init__(self, win):
        super().__init__()
        self.win, self.test = win, None
        cfg = win.cfg
        v = QVBoxLayout(self)
        v.setContentsMargins(0, 0, 0, 0)
        v.setSpacing(14)

        c, cl = card(QVBoxLayout, (18, 14, 18, 14), 12)
        r1 = QHBoxLayout()
        r1.setSpacing(12)
        self.l_srv = QLabel()
        self.combo = Combo()
        self.combo.setMinimumWidth(260)
        self.combo.currentIndexChanged.connect(self.combo_changed)
        r1.addWidget(self.l_srv)
        r1.addWidget(self.combo, 1)
        cl.addLayout(r1)
        self.cust = QWidget()
        cb = QHBoxLayout(self.cust)
        cb.setContentsMargins(0, 0, 0, 0)
        cb.setSpacing(8)
        self.custom = QLineEdit(cfg["st_custom"])
        self.custom.setLayoutDirection(Qt.LeftToRight)
        self.custom.editingFinished.connect(lambda: self.put("st_custom", self.custom.text().strip()))
        pb = IconButton("paste", 40)
        pb.clicked.connect(lambda: (self.custom.setText(QApplication.clipboard().text().strip()),
                                    self.put("st_custom", self.custom.text())))
        cb.addWidget(self.custom, 1)
        cb.addWidget(pb)
        cl.addWidget(self.cust)
        r2 = QHBoxLayout()
        r2.setSpacing(12)
        self.l_dur = QLabel()
        self.seg = Segmented(["5", "10", "20"], {5: 0, 10: 1, 20: 2}.get(int(cfg["st_secs"]), 1))
        self.seg.changed.connect(lambda i: self.put("st_secs", (5, 10, 20)[i]))
        self.l_conn = QLabel()
        self.conns = Stepper(1, 16, int(cfg["st_conns"]), 1, 112)
        self.conns.changed.connect(lambda n: self.put("st_conns", n))
        r2.addWidget(self.l_dur)
        r2.addWidget(self.seg)
        r2.addStretch()
        r2.addWidget(self.l_conn)
        r2.addWidget(self.conns)
        cl.addLayout(r2)
        v.addWidget(c)

        res, rl = card(QVBoxLayout, (18, 14, 18, 16), 10)
        self.gauge = Gauge()
        self.gauge.clicked.connect(self.show_chart)
        rl.addWidget(self.gauge, 0, Qt.AlignHCenter)
        self.status = QLabel()
        self.status.setObjectName("muted")
        self.status.setAlignment(Qt.AlignCenter)
        rl.addWidget(self.status)
        tiles = QHBoxLayout()
        tiles.setSpacing(10)
        self.t_cap, self.t_val = [], []
        for _ in range(4):
            f = QFrame()
            f.setObjectName("inner")
            tl = QVBoxLayout(f)
            tl.setContentsMargins(12, 9, 12, 9)
            tl.setSpacing(2)
            cap, val = QLabel(), QLabel("—")
            cap.setObjectName("small")
            val.setObjectName("name")
            for x in (cap, val):
                x.setAlignment(Qt.AlignCenter)
            val.setLayoutDirection(Qt.LeftToRight)
            tl.addWidget(cap)
            tl.addWidget(val)
            tiles.addWidget(f, 1)
            self.t_cap.append(cap)
            self.t_val.append(val)
        rl.addLayout(tiles)
        self.btn = QPushButton()
        self.btn.setObjectName("primary")
        self.btn.setCursor(Qt.PointingHandCursor)
        self.btn.setFixedWidth(220)
        self.btn.clicked.connect(self.toggle)
        rl.addWidget(self.btn, 0, Qt.AlignHCenter)
        self.note = QLabel()
        self.note.setObjectName("small")
        self.note.setAlignment(Qt.AlignCenter)
        self.note.setWordWrap(True)
        rl.addWidget(self.note)
        v.addWidget(res, 1)
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.poll)
        self.retranslate()

    def put(self, k, val):
        self.win.cfg[k] = val
        save_settings(self.win.cfg)

    def running(self):
        return self.test is not None and self.test.state in ("probing", "running")

    def fill_combo(self):
        self.combo.blockSignals(True)
        self.combo.clear()
        self.combo.addItem(tr("st_auto"), "auto")
        for i, (n, _u) in enumerate(SPEED_SERVERS):
            self.combo.addItem(n, str(i))
        self.combo.addItem(tr("st_custom"), "custom")
        self.combo.setCurrentIndex(max(0, self.combo.findData(self.win.cfg["st_server"])))
        self.combo.blockSignals(False)
        self.cust.setVisible(self.combo.currentData() == "custom")

    def combo_changed(self, _):
        d = self.combo.currentData()
        self.put("st_server", d)
        self.cust.setVisible(d == "custom")

    def retranslate(self):
        self.l_srv.setText(tr("st_server"))
        self.l_dur.setText(tr("st_dur") + " (" + tr("st_secs") + ")")
        self.l_conn.setText(tr("conns"))
        self.custom.setPlaceholderText(tr("st_link_ph"))
        self.fill_combo()
        for cap, k in zip(self.t_cap, ("st_avg", "st_peak", "st_ping", "st_srv")):
            cap.setText(tr(k))
        self.note.setText(tr("st_note"))
        self.btn.setText(tr("st_stop") if self.running() else tr("st_start"))
        if self.test is None:
            self.status.setText(tr("st_hint"))
        self.conns._show()

    def toggle(self):
        if self.running():
            self.test.cancel()
            return
        mode, custom = self.combo.currentData(), self.custom.text().strip()
        if mode == "custom" and not custom.lower().startswith("http"):
            self.status.setText(tr("st_link_ph"))
            return
        self.test = SpeedTest(mode, custom, self.conns.val, (5, 10, 20)[self.seg.index()])
        self.test.start()
        self.gauge.set_value(0.0, "")
        for v in self.t_val:
            v.setText("—")
        self.btn.setText(tr("st_stop"))
        self.timer.start(150)

    @staticmethod
    def mbps(bps):
        return bps * 8 / 1e6

    def poll(self):
        t = self.test
        if t is None:
            self.timer.stop()
            return
        st = t.state
        if st == "probing":
            self.status.setText(tr("st_probe"))
        elif st == "running":
            self.status.setText(f"{tr('st_run')}   {num(int(t.elapsed))} / {num(t.seconds)} {tr('st_secs')}")
            self.gauge.set_value(self.mbps(t.speed), num(fmt_speed(t.speed)))
            self.t_val[3].setText(t.server)
            if t.ping is not None:
                self.t_val[2].setText(f"{num(t.ping)} ms")
        else:
            self.timer.stop()
            self.btn.setText(tr("st_start"))
            if st == "error":
                self.status.setText(tr("st_err"))
                self.gauge.set_value(0.0, "")
                return
            self.status.setText(tr("st_done") if st == "done" else tr("st_stopped"))
            self.gauge.set_value(self.mbps(t.avg), num(fmt_speed(t.avg)))
            self.t_val[0].setText(num(f"{self.mbps(t.avg):.1f} Mbps"))
            self.t_val[1].setText(num(f"{self.mbps(t.peak):.1f} Mbps"))
            self.t_val[2].setText(f"{num(t.ping)} ms" if t.ping is not None else "—")
            self.t_val[3].setText(t.server)

    def show_chart(self):
        t = self.test
        if t is not None and len(t.samples) > 1:
            ChartDialog(self.win, hist=lambda: t.samples, title=tr("nav_speed"),
                        speed_fn=lambda: t.speed).exec()


# ================================================================ multi-connection page
class LinkRow(QFrame):
    def __init__(self, page, info):
        super().__init__()
        self.page, self.info, self.test = page, info, None
        self.setObjectName("inner")
        lay = QHBoxLayout(self)
        lay.setContentsMargins(12, 10, 12, 10)
        lay.setSpacing(12)
        self.tg = Toggle(page.enabled(info["name"]))
        self.tg.toggled.connect(lambda v: page.set_enabled(info["name"], v))
        lay.addWidget(self.tg)
        lay.addWidget(Glyph("wifi" if info["kind"] == "wifi" else "globe", 38))
        col = QVBoxLayout()
        col.setSpacing(1)
        self.t1, self.t2 = QLabel(), QLabel()
        self.t1.setObjectName("name")
        self.t2.setObjectName("small")
        self.t2.setLayoutDirection(Qt.LeftToRight)
        col.addWidget(self.t1)
        col.addWidget(self.t2)
        lay.addLayout(col, 1)
        self.res = QLabel()
        self.res.setObjectName("small")
        self.res.setLayoutDirection(Qt.LeftToRight)
        self.speed = QLabel()
        self.speed.setObjectName("name")
        self.speed.setLayoutDirection(Qt.LeftToRight)
        self.speed.setFixedWidth(92)
        self.speed.setAlignment(Qt.AlignCenter)
        self.stat = QLabel()
        self.stat.setFixedWidth(86)
        self.stat.setAlignment(Qt.AlignCenter)
        self.btn = IconButton("speed", 34, tip=tr("ml_test"))
        self.btn.clicked.connect(self.run_test)
        for w in (self.res, self.speed, self.stat, self.btn):
            lay.addWidget(w)
        self.tm = QTimer(self)
        self.tm.timeout.connect(self.poll_test)
        self.refresh(info)

    def refresh(self, info, link=None):
        self.info = info
        kind = {"wifi": "Wi-Fi", "ethernet": "LAN"}.get(info["kind"], "")
        self.t1.setText(info["ssid"] or info["name"])
        self.t2.setText("  ·  ".join(x for x in (kind, info["name"] if info["ssid"] else "", info["ip"]) if x))
        if link is None:
            return
        if not info["up"]:
            txt, col = tr("ml_down"), P["bad"]
        elif link.bad_until > time.time():
            txt, col = tr("ml_bad"), P["warn"]
        else:
            txt, col = tr("ml_ok"), P["ok"]
        self.stat.setText(txt)
        self.stat.setStyleSheet(f"color:{col}; font-size:12px; font-weight:700;")
        self.speed.setText(num(fmt_speed(link.speed)) if link.speed > 1 else "")

    def run_test(self):
        if self.test is not None and self.test.state in ("probing", "running"):
            return
        self.test = SpeedTest("auto", "", 2, 5, ip=self.info["ip"])
        self.test.start()
        self.res.setText("…")
        self.tm.start(300)

    def poll_test(self):
        t = self.test
        if t is None or t.state in ("probing", "running"):
            return
        self.tm.stop()
        self.res.setText(tr("ml_failed") if t.state == "error" else num(f"{t.avg * 8 / 1e6:.1f} Mbps"))


class WifiRow(QFrame):
    def __init__(self, page, adapter, ssid, profiles):
        super().__init__()
        self.page, self.adapter = page, adapter
        self.setObjectName("inner")
        lay = QHBoxLayout(self)
        lay.setContentsMargins(12, 10, 12, 10)
        lay.setSpacing(10)
        lay.addWidget(Glyph("wifi", 36))
        col = QVBoxLayout()
        col.setSpacing(1)
        a, b = QLabel(adapter), QLabel(ssid or tr("ml_notconn"))
        a.setObjectName("name")
        b.setObjectName("small")
        col.addWidget(a)
        col.addWidget(b)
        lay.addLayout(col, 1)
        self.combo = Combo()
        self.combo.setMinimumWidth(170)
        for p in profiles:
            self.combo.addItem(p, p)
        lay.addWidget(self.combo)
        self.btn = QPushButton(tr("ml_connect"))
        self.btn.setObjectName("ghost")
        self.btn.setCursor(Qt.PointingHandCursor)
        self.btn.clicked.connect(self.go)
        lay.addWidget(self.btn)

    def go(self):
        prof = self.combo.currentData()
        if not prof:
            return
        self.btn.setEnabled(False)
        self.btn.setText(tr("ml_wait"))
        ad = self.adapter
        self.page.win.spawn(lambda: wifi_connect(prof, ad), self.done)

    def done(self, r):
        self.btn.setEnabled(True)
        self.btn.setText(tr("ml_connect"))
        QTimer.singleShot(4000, lambda: self.page.refresh(True))


class AddNetworkDialog(Sheet):
    def __init__(self, win, adapters):
        super().__init__(win, 440)
        self.win = win
        h = QLabel(tr("ml_add"))
        h.setObjectName("h1")
        self.body.addWidget(h)
        cap = QLabel(tr("ml_adapter"))
        cap.setObjectName("muted")
        self.body.addWidget(cap)
        self.ad = Combo()
        for a in adapters:
            self.ad.addItem(a, a)
        self.body.addWidget(self.ad)
        row = QHBoxLayout()
        self.found = Combo()
        self.found.currentIndexChanged.connect(lambda _: self.ssid.setText(self.found.currentData() or self.ssid.text()))
        sb = IconButton("refresh", 40, tip=tr("ml_scan"))
        sb.clicked.connect(self.scan)
        row.addWidget(self.found, 1)
        row.addWidget(sb)
        self.body.addLayout(row)
        self.ssid = QLineEdit()
        self.ssid.setPlaceholderText(tr("ml_ssid"))
        self.pwd = QLineEdit()
        self.pwd.setPlaceholderText(tr("pwd"))
        self.pwd.setEchoMode(QLineEdit.Password)
        self.body.addWidget(self.ssid)
        self.body.addWidget(self.pwd)
        self.err = QLabel()
        self.err.setObjectName("err")
        self.err.setWordWrap(True)
        self.body.addWidget(self.err)
        self.ok = self.buttons("add", self.go)

    def scan(self):
        ad = self.ad.currentData()
        if not ad:
            return
        self.err.setText(tr("ml_wait"))
        self.win.spawn(lambda: wifi_scan(ad), self.on_scan)

    def on_scan(self, r):
        self.err.setText("")
        self.found.blockSignals(True)
        self.found.clear()
        if not isinstance(r, Exception):
            for n in r:
                self.found.addItem(n, n)
        self.found.blockSignals(False)
        if self.found.count():
            self.ssid.setText(self.found.currentData())

    def go(self):
        ssid, ad = self.ssid.text().strip(), self.ad.currentData()
        if not ssid or not ad:
            self.err.setText(tr("ml_ssid"))
            return
        pwd = self.pwd.text()
        self.ok.setEnabled(False)
        self.err.setText(tr("ml_wait"))
        self.win.spawn(lambda: wifi_add_profile(ssid, pwd, ad), self.done)

    def done(self, r):
        self.ok.setEnabled(True)
        if isinstance(r, Exception) or not r[0]:
            self.err.setText(tr("e_other") if isinstance(r, Exception) else (r[1] or tr("e_other"))[:140])
            return
        self.accept()


class MultiLinkPage(QWidget):
    def __init__(self, win):
        super().__init__()
        self.win, self.infos, self.rows, self.busy, self._sig = win, [], {}, False, None
        self.wifi_names, self.profiles, self.last_full, self.wrows = [], [], 0.0, []
        cfg = win.cfg
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        sc = QScrollArea()
        sc.setWidgetResizable(True)
        sc.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        holder = QWidget()
        v = QVBoxLayout(holder)
        v.setContentsMargins(0, 0, 6, 0)
        v.setSpacing(14)

        m, ml = card()
        self.h_title = QLabel()
        self.h_title.setObjectName("h2")
        self.h_desc = QLabel()
        self.h_desc.setObjectName("muted")
        self.h_desc.setWordWrap(True)
        ml.addWidget(self.h_title)
        ml.addWidget(self.h_desc)
        r = QHBoxLayout()
        self.l_use = QLabel()
        self.l_use.setWordWrap(True)
        self.tg = Toggle(bool(cfg.get("multi_on")))
        self.tg.toggled.connect(self.set_on)
        r.addWidget(self.l_use, 1)
        r.addWidget(self.tg)
        ml.addLayout(r)
        self.sum = QLabel()
        self.sum.setObjectName("small")
        ml.addWidget(self.sum)
        v.addWidget(m)

        lc, ll = card()
        head = QHBoxLayout()
        self.h_links = QLabel()
        self.h_links.setObjectName("h2")
        head.addWidget(self.h_links)
        head.addStretch()
        self.b_ref = IconButton("refresh", 32)
        self.b_ref.clicked.connect(lambda: self.refresh(True))
        head.addWidget(self.b_ref)
        ll.addLayout(head)
        self.vl = QVBoxLayout()
        self.vl.setSpacing(8)
        ll.addLayout(self.vl)
        self.none = QLabel()
        self.none.setObjectName("muted")
        self.none.setWordWrap(True)
        ll.addWidget(self.none)
        v.addWidget(lc)

        wc, wl = card()
        self.h_wifi = QLabel()
        self.h_wifi.setObjectName("h2")
        wl.addWidget(self.h_wifi)
        self.wbox = QVBoxLayout()
        self.wbox.setSpacing(8)
        wl.addLayout(self.wbox)
        self.nowifi = QLabel()
        self.nowifi.setObjectName("muted")
        wl.addWidget(self.nowifi)
        self.b_add = QPushButton()
        self.b_add.setObjectName("ghost")
        self.b_add.setCursor(Qt.PointingHandCursor)
        self.b_add.clicked.connect(self.add_network)
        wl.addWidget(self.b_add, 0, Qt.AlignLeft)
        self.hint = QLabel()
        self.hint.setObjectName("small")
        self.hint.setWordWrap(True)
        wl.addWidget(self.hint)
        v.addWidget(wc)
        v.addStretch()
        sc.setWidget(holder)
        outer.addWidget(sc)
        self.wc = wc
        self.wc.setVisible(sys.platform.startswith("win"))
        self.retranslate()

    # ---- settings
    def enabled(self, name):
        return bool(self.win.cfg.get("multi_links", {}).get(name, True))

    def set_enabled(self, name, v):
        self.win.cfg.setdefault("multi_links", {})[name] = v
        save_settings(self.win.cfg)
        self.win.apply_links()
        self.update_summary()

    def set_on(self, v):
        self.win.cfg["multi_on"] = v
        save_settings(self.win.cfg)
        if v:
            self.refresh(True)
        self.win.apply_links()
        self.update_summary()

    def update_summary(self):
        n = sum(1 for l in self.win.mgr.eng.links if l.enabled and l.up)
        self.sum.setText(tr("ml_sum", n=n) + ("   " + tr("ml_one") if len(self.infos) < 2 else ""))

    def retranslate(self):
        self.h_title.setText(tr("ml_title"))
        self.h_desc.setText(tr("ml_desc"))
        self.l_use.setText(tr("ml_use"))
        self.h_links.setText(tr("ml_links"))
        self.h_wifi.setText(tr("ml_wifi"))
        self.b_add.setText("  " + tr("ml_add"))
        self.hint.setText(tr("ml_hint"))
        self.nowifi.setText(tr("ml_nowifi"))
        self.none.setText(tr("ml_none"))
        self.update_summary()
        self._sig = None
        self.rebuild()

    # ---- data
    def refresh(self, full=True):
        if self.busy:
            return
        self.busy = True

        def work():
            links = list_links(full)
            wifi = (wifi_adapters(), wifi_profiles()) if (full and sys.platform.startswith("win")) else None
            return links, wifi

        self.win.spawn(work, self.on_data)

    def on_data(self, r):
        self.busy = False
        if isinstance(r, Exception):
            return
        links, wifi = r
        self.infos = links
        if wifi is not None:
            self.wifi_names, self.profiles = wifi
            self.last_full = time.time()
        self.win.apply_links()
        self.rebuild()

    def rebuild(self):
        sig = (tuple((i["name"], i["ip"], i["kind"]) for i in self.infos), tuple(self.wifi_names), tuple(self.profiles))
        if sig != self._sig:
            self._sig = sig
            for r in self.rows.values():
                r.setParent(None)
                r.deleteLater()
            self.rows = {}
            for i in self.infos:
                row = LinkRow(self, i)
                self.rows[i["name"]] = row
                self.vl.addWidget(row)
            for r in self.wrows:
                r.setParent(None)
                r.deleteLater()
            self.wrows = []
            ssids = {i["name"]: i["ssid"] for i in self.infos}
            for n in self.wifi_names:
                r = WifiRow(self, n, ssids.get(n, ""), self.profiles)
                self.wrows.append(r)
                self.wbox.addWidget(r)
            self.nowifi.setVisible(not self.wifi_names)
            self.b_add.setVisible(bool(self.wifi_names))
        self.none.setVisible(not self.infos)
        self.sync()

    def sync(self):
        links = {l.name: l for l in self.win.mgr.eng.links}
        for i in self.infos:
            row = self.rows.get(i["name"])
            if row:
                row.refresh(i, links.get(i["name"]))
        self.update_summary()
        if time.time() - self.last_full > 12 and not self.busy:
            self.refresh(True)

    def add_network(self):
        if self.wifi_names and AddNetworkDialog(self.win, self.wifi_names).exec() == QDialog.Accepted:
            self.refresh(True)
            QTimer.singleShot(4000, lambda: self.refresh(True))


# ================================================================ YouTube page
YT_HOSTS = ("youtube.com", "youtu.be", "youtube-nocookie.com")
DRM_HOSTS = ("spotify.com", "netflix.com", "disneyplus.com", "primevideo.com", "hbomax.com", "max.com",
             "hulu.com", "tv.apple.com", "music.apple.com", "deezer.com", "tidal.com")
PLATFORMS = [("youtube", "#FF4D4D", "YouTube"), ("instagram", "#E1306C", "Instagram"), ("tiktok", "#25D9D0", "TikTok"),
             ("soundcloud", "#FF7700", "SoundCloud"), ("x", "#A0A0AA", "X (Twitter)"), ("facebook", "#4C8DFF", "Facebook")]


def host_of(url):
    return urlparse(url).netloc.lower().split(":")[0]


def is_yt(url):
    h = host_of(url)
    return any(h == d or h.endswith("." + d) for d in YT_HOSTS)


def is_drm(url):
    h = host_of(url)
    return any(h == d or h.endswith("." + d) for d in DRM_HOSTS)


def yt_fetch(url, cfg):
    import yt_dlp
    import requests
    yt = is_yt(url)
    pl = yt and (("list=" in url and "v=" not in url) or "/playlist" in url)
    opts = {"quiet": True, "no_warnings": True, "skip_download": True, "socket_timeout": 20,
            "extract_flat": "in_playlist", "noplaylist": bool(yt and not pl)}
    opts.update(auth_opts(cfg))
    with yt_dlp.YoutubeDL(opts) as ydl:
        info = ydl.extract_info(url, download=False)
    out = {"url": url, "title": info.get("title") or "video", "site": info.get("extractor_key") or "",
           "channel": info.get("uploader") or info.get("channel") or "", "duration": info.get("duration") or 0,
           "playlist": False, "entries": [], "heights": [], "sizes": {}, "audio_size": 0, "audio_only": False,
           "thumb": b""}
    if info.get("_type") == "playlist":
        out["playlist"] = True
        for e in info.get("entries") or []:
            if not e:
                continue
            u = e.get("webpage_url") or e.get("url") or ""
            if not u.startswith("http"):
                if yt and e.get("id"):
                    u = "https://www.youtube.com/watch?v=" + str(e["id"])
                else:
                    continue
            out["entries"].append((e.get("title") or "video", u))
    else:
        has_audio = False
        for f in info.get("formats") or []:
            sz = f.get("filesize") or f.get("filesize_approx") or 0
            if f.get("vcodec") not in (None, "none") and f.get("height"):
                h = int(f["height"])
                out["sizes"][h] = max(out["sizes"].get(h, 0), sz)
            elif f.get("acodec") not in (None, "none") and f.get("vcodec") in (None, "none"):
                out["audio_size"] = max(out["audio_size"], sz)
                has_audio = True
        out["heights"] = sorted(out["sizes"], reverse=True)
        out["audio_only"] = has_audio and not out["heights"] and not info.get("height")
        if not out["audio_only"] and not out["heights"] and info.get("ext") in ("mp3", "m4a", "opus", "ogg", "wav", "flac"):
            out["audio_only"] = True
    turl = info.get("thumbnail") or ""
    if not turl and info.get("thumbnails"):
        turl = info["thumbnails"][-1].get("url", "")
    if turl:
        try:
            out["thumb"] = requests.get(turl, timeout=10).content
        except Exception:
            pass
    return out


class YouTubePage(QWidget):
    HEIGHTS = [2160, 1440, 1080, 720, 480, 360, 240, 144]
    AFMT = [("MP3", "mp3"), ("M4A", "m4a"), ("Opus", "opus"), ("FLAC", "flac"), ("WAV", "wav"), ("AAC", "aac"), ("OGG", "vorbis")]
    ABR = [("320 kbps", 320), ("256 kbps", 256), ("192 kbps", 192), ("128 kbps", 128)]

    def __init__(self, win):
        super().__init__()
        self.win, self.data, self.job = win, None, None
        v = QVBoxLayout(self)
        v.setContentsMargins(0, 0, 0, 0)
        v.setSpacing(12)
        r = QHBoxLayout()
        r.setSpacing(8)
        self.url = QLineEdit()
        self.url.returnPressed.connect(self.fetch)
        self.b_paste = IconButton("paste", 40)
        self.b_paste.clicked.connect(lambda: self.url.setText(QApplication.clipboard().text().strip()))
        self.b_fetch = QPushButton()
        self.b_fetch.setObjectName("primary")
        self.b_fetch.setCursor(Qt.PointingHandCursor)
        self.b_fetch.clicked.connect(self.fetch)
        r.addWidget(self.url, 1)
        r.addWidget(self.b_paste)
        r.addWidget(self.b_fetch)
        v.addLayout(r)
        strip = QHBoxLayout()
        strip.setSpacing(8)
        for kind, color, name in PLATFORMS:
            g = Glyph(kind, 34, color)
            g.setToolTip(name)
            strip.addWidget(g)
        self.pf_more = QLabel()
        self.pf_more.setObjectName("small")
        strip.addWidget(self.pf_more)
        strip.addStretch()
        v.addLayout(strip)

        self.ban = QFrame()
        self.ban.setObjectName("warn")
        bl = QHBoxLayout(self.ban)
        bl.setContentsMargins(14, 10, 10, 10)
        bl.setSpacing(10)
        bl.addWidget(Glyph("settings", 38, P["warn"]))
        bc = QVBoxLayout()
        bc.setSpacing(2)
        self.ban_t, self.ban_s = QLabel(), QLabel()
        self.ban_t.setWordWrap(True)
        self.ban_s.setWordWrap(True)
        self.ban_s.setObjectName("small")
        bc.addWidget(self.ban_t)
        bc.addWidget(self.ban_s)
        bl.addLayout(bc, 1)
        self.b_get = QPushButton()
        self.b_get.setObjectName("ghost")
        self.b_get.clicked.connect(lambda: QDesktopServices.openUrl(QUrl("https://www.gyan.dev/ffmpeg/builds/")))
        self.b_loc = QPushButton()
        self.b_loc.setObjectName("ghost")
        self.b_loc.clicked.connect(self.locate_ffmpeg)
        bl.addWidget(self.b_get)
        bl.addWidget(self.b_loc)
        v.addWidget(self.ban)

        self.stat = QWidget()
        sl = QHBoxLayout(self.stat)
        sl.setContentsMargins(4, 0, 4, 0)
        self.spin = Spinner(20)
        self.stat_t = QLabel()
        self.stat_t.setObjectName("muted")
        sl.addWidget(self.spin)
        sl.addWidget(self.stat_t)
        sl.addStretch()
        self.stat.setVisible(False)
        v.addWidget(self.stat)

        self.info, il = card(QHBoxLayout, (14, 14, 16, 14), 16)
        self.thumb = Thumb()
        il.addWidget(self.thumb)
        ic = QVBoxLayout()
        ic.setSpacing(4)
        self.title = QLabel()
        self.title.setObjectName("h2")
        self.title.setWordWrap(True)
        self.meta = QLabel()
        self.meta.setObjectName("muted")
        ic.addWidget(self.title)
        ic.addWidget(self.meta)
        ic.addStretch()
        il.addLayout(ic, 1)
        self.info.setVisible(False)
        v.addWidget(self.info)

        self.opt, grid = card(QGridLayout, (18, 16, 18, 16), 10)
        self.grid, self.rowmap, self.lab = grid, {}, {}
        grid.setColumnStretch(0, 1)
        self.seg = Segmented(["", ""])
        self.seg.changed.connect(self.mode_changed)
        self.cq, self.cc, self.ca, self.cb = Combo(), Combo(), Combo(), Combo()
        for c in (self.cq, self.cc, self.ca, self.cb):
            c.setMinimumWidth(190)
        self.cq.currentIndexChanged.connect(self.upd_est)
        self.ca.currentIndexChanged.connect(self.upd_abr)
        self.folder = QLineEdit(win.cfg["folder"])
        fb = IconButton("folder", 40)
        fb.clicked.connect(self.browse)
        fw = QWidget()
        fl = QHBoxLayout(fw)
        fl.setContentsMargins(0, 0, 0, 0)
        fl.setSpacing(6)
        fl.addWidget(self.folder, 1)
        fl.addWidget(fb)
        self.tg_pl = Toggle(True)
        for key, w in (("m_video", self.seg), ("quality", self.cq), ("container", self.cc), ("a_fmt", self.ca),
                       ("bitrate", self.cb), ("save_to", fw), ("pl_all", self.tg_pl)):
            self.add_row(key, w)
        self.est = QLabel()
        self.est.setObjectName("muted")
        self.b_dl = QPushButton()
        self.b_dl.setObjectName("primary")
        self.b_dl.setCursor(Qt.PointingHandCursor)
        self.b_dl.clicked.connect(self.download)
        bot = QHBoxLayout()
        bot.addWidget(self.est, 1)
        bot.addWidget(self.b_dl)
        grid.addLayout(bot, grid.rowCount(), 0, 1, 2)
        self.opt.setVisible(False)
        v.addWidget(self.opt)
        self.err = QLabel()
        self.err.setObjectName("err")
        v.addWidget(self.err)
        v.addStretch()
        self.retranslate()

    def add_row(self, key, w):
        r = self.grid.rowCount()
        l = QLabel()
        self.lab[key] = l
        self.grid.addWidget(l, r, 0)
        self.grid.addWidget(w, r, 1, Qt.AlignRight)
        self.rowmap[key] = (l, w)

    def show_row(self, key, on):
        for w in self.rowmap[key]:
            w.setVisible(on)

    def retranslate(self):
        self.url.setPlaceholderText(tr("yt_ph"))
        self.pf_more.setText(tr("pf_more"))
        self.b_fetch.setText(tr("fetch"))
        self.stat_t.setText(tr("fetching"))
        self.seg.set_labels([tr("m_video"), tr("m_audio")])
        self.lab["m_video"].setText(tr("m_video") + " / " + tr("m_audio"))
        for k in ("quality", "container", "a_fmt", "bitrate", "save_to"):
            self.lab[k].setText(tr(k))
        self.lab["pl_all"].setText(tr("pl_all", n=len(self.data["entries"])) if self.data and self.data["playlist"] else "")
        self.b_dl.setText("  " + tr("yt_dl"))
        self.b_get.setText(tr("ff_get"))
        self.b_loc.setText(tr("ff_loc"))
        self.ban_t.setText(tr("ff_missing"))
        self.ban_s.setText(tr("ff_hint"))
        self.check_tools()
        if self.data:
            self.fill_combos(keep=True)
            self.show_info()

    # ---- tools
    def ffmpeg(self):
        return find_ffmpeg(self.win.cfg.get("ffmpeg", ""))

    def check_tools(self):
        try:
            import yt_dlp  # noqa
            have = True
        except Exception:
            have = False
        if not have:
            self.ban_t.setText(tr("ytdlp_missing"))
            self.ban_s.setText("")
            self.b_get.hide(); self.b_loc.hide()
            self.ban.setVisible(True)
            self.b_fetch.setEnabled(False)
            return
        self.b_fetch.setEnabled(True)
        self.ban.setVisible(self.ffmpeg() is None)
        self.b_get.show(); self.b_loc.show()

    def locate_ffmpeg(self):
        f, _ = QFileDialog.getOpenFileName(self, "ffmpeg", "", "ffmpeg (ffmpeg.exe ffmpeg);;All (*)")
        if f:
            self.win.cfg["ffmpeg"] = f
            save_settings(self.win.cfg)
            self.check_tools()
            if self.data:
                self.fill_combos()

    def browse(self):
        d = QFileDialog.getExistingDirectory(self, tr("save_to"), self.folder.text())
        if d:
            self.folder.setText(d)

    # ---- fetch
    def fetch(self):
        u = self.url.text().strip()
        if not u.lower().startswith("http") or self.job is not None:
            self.err.setText(tr("yt_err"))
            return
        if is_drm(u):
            self.err.setText(tr("drm"))
            return
        self.err.setText("")
        self.data = None
        self.info.setVisible(False)
        self.opt.setVisible(False)
        self.stat.setVisible(True)
        cfg = self.win.cfg
        self.job = self.win.spawn(lambda: yt_fetch(u, cfg), self.on_info)

    def on_info(self, r):
        self.job = None
        self.stat.setVisible(False)
        if isinstance(r, Exception) or not r:
            msg = str(r).lower() if isinstance(r, Exception) else ""
            login = any(w in msg for w in ("login", "cookies", "sign in", "private", "rate-limit", "empty media"))
            self.err.setText(tr("yt_login") if login else tr("yt_err"))
            return
        self.data = r
        self.thumb.set_bytes(r["thumb"])
        self.seg.btns[0].setEnabled(not r["audio_only"])
        if r["audio_only"]:
            self.seg.set_index(1)
        self.fill_combos()
        self.show_info()
        self.info.setVisible(True)
        self.opt.setVisible(True)

    def show_info(self):
        d = self.data
        self.title.setText(d["title"] if not d["playlist"] else f"{d['title']}")
        bits = [x for x in (d.get("site"), d["channel"]) if x]
        if d["duration"]:
            bits.append(num(fmt_eta(d["duration"])))
        if d["playlist"]:
            bits.append(tr("links_n", n=len(d["entries"])))
        self.meta.setText("  ·  ".join(bits))
        self.lab["pl_all"].setText(tr("pl_all", n=len(d["entries"])) if d["playlist"] else "")

    def fill_combos(self, keep=False):
        d, ff = self.data, self.ffmpeg()
        qi, ci, ai = self.cq.currentIndex(), self.cc.currentIndex(), self.ca.currentIndex()
        for c in (self.cq, self.cc, self.ca, self.cb):
            c.blockSignals(True)
            c.clear()
        self.cq.addItem(tr("best"), 0)
        for h in (d["heights"] if not d["playlist"] and d["heights"] else self.HEIGHTS):
            tag = {2160: " 4K", 1440: " 2K", 1080: " Full HD"}.get(h, "")
            sz = d["sizes"].get(h, 0)
            self.cq.addItem(f"{num(h)}p{tag}" + (f"   ~{num(fmt_size(sz + d['audio_size']))}" if sz else ""), h)
        if ff:
            for t, c in (("MP4", "mp4"), ("MKV", "mkv"), ("WEBM", "webm")):
                self.cc.addItem(t, c)
            for t, c in self.AFMT:
                self.ca.addItem(t, c)
        else:
            self.cc.addItem("MP4 (" + tr("orig") + ")", "mp4")
            self.ca.addItem(tr("orig"), "orig")
        for t, b in self.ABR:
            self.cb.addItem(t, b)
        if keep:
            for c, i in ((self.cq, qi), (self.cc, ci), (self.ca, ai)):
                if 0 <= i < c.count():
                    c.setCurrentIndex(i)
        for c in (self.cq, self.cc, self.ca, self.cb):
            c.blockSignals(False)
        self.mode_changed(self.seg.index())

    def mode_changed(self, i):
        video = i == 0
        pl = bool(self.data and self.data["playlist"])
        self.show_row("quality", video)
        self.show_row("container", video and self.ffmpeg() is not None)
        self.show_row("a_fmt", not video)
        self.show_row("pl_all", pl)
        self.upd_abr()
        self.upd_est()

    def upd_abr(self, *_):
        audio = self.seg.index() == 1
        code = self.ca.currentData()
        self.show_row("bitrate", audio and self.ffmpeg() is not None and code in ("mp3", "m4a", "aac", "opus", "vorbis"))

    def estimate(self):
        d = self.data
        if not d or d["playlist"]:
            return 0
        if self.seg.index() == 1:
            return d["audio_size"]
        h = self.cq.currentData() or 0
        sz = d["sizes"].get(h, 0) if h else (max(d["sizes"].values()) if d["sizes"] else 0)
        return sz + d["audio_size"] if sz else 0

    def upd_est(self, *_):
        e = self.estimate()
        self.est.setText(f"{tr('est')} {num(fmt_size(e))}" if e else "")

    # ---- download
    def download(self):
        d = self.data
        if not d:
            return
        f = self.folder.text().strip()
        try:
            os.makedirs(f, exist_ok=True)
        except OSError:
            f = ""
        if not f:
            self.err.setText(tr("bad_folder"))
            return
        self.err.setText("")
        opts = {"mode": "video" if self.seg.index() == 0 else "audio", "height": self.cq.currentData() or 0,
                "container": self.cc.currentData() or "mp4", "acodec": self.ca.currentData() or "mp3",
                "abr": self.cb.currentData() or 0, "est": self.estimate()}
        mgr = self.win.mgr
        if d["playlist"] and self.tg_pl.isChecked():
            for title, u in d["entries"]:
                mgr.add_yt(u, title, f, dict(opts, est=0))
            n = len(d["entries"])
        else:
            mgr.add_yt(d["url"], d["title"], f, opts)
            n = 1
        self.win.toast.show_msg(tr("t_added", n=n))


# ================================================================ settings page
class SettingsPage(QWidget):
    def __init__(self, win):
        super().__init__()
        self.win, self.lab, self.cards = win, {}, {}
        cfg = win.cfg
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        sc = QScrollArea()
        sc.setWidgetResizable(True)
        sc.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        holder = QWidget()
        v = QVBoxLayout(holder)
        v.setContentsMargins(0, 0, 6, 0)
        v.setSpacing(14)

        def section(key):
            c, l = card()
            t = QLabel()
            t.setObjectName("h2")
            self.cards[key] = t
            l.addWidget(t)
            v.addWidget(c)
            return l

        def toggle(lay, key, lab, side=None):
            r = QHBoxLayout()
            l = QLabel()
            l.setWordWrap(True)
            self.lab[lab] = l
            t = Toggle(bool(cfg[key]))
            t.toggled.connect(lambda val, k=key: self.put(k, val, side))
            r.addWidget(l, 1)
            r.addWidget(t)
            lay.addLayout(r)
            return t

        g = section("s_general")
        r = QHBoxLayout()
        l = QLabel()
        self.lab["accent"] = l
        r.addWidget(l, 1)
        self.sw = []
        for n in ACCENTS:
            s = Swatch(n, n == cfg["accent"])
            s.clicked.connect(lambda _=False, n=n: self.pick_accent(n))
            self.sw.append(s)
            r.addWidget(s)
        g.addLayout(r)
        toggle(g, "anim_bg", "anim_bg", lambda v: win.root.set_animated(v))
        toggle(g, "startup", "startup", set_startup)
        toggle(g, "start_min", "start_min")
        toggle(g, "close_tray", "close_tray")
        toggle(g, "notify", "notify")
        toggle(g, "clip", "clip")

        b = section("s_behavior")
        toggle(b, "resume_start", "resume_start")
        toggle(b, "ask_loc", "ask_loc")
        self.lab["def_folder"] = QLabel()
        self.lab["def_folder"].setObjectName("muted")
        b.addWidget(self.lab["def_folder"])
        fr = QHBoxLayout()
        self.folder = QLineEdit(cfg["folder"])
        self.folder.editingFinished.connect(lambda: self.put("folder", self.folder.text().strip() or cfg["folder"]))
        fb = IconButton("folder", 40)
        fb.clicked.connect(self.browse)
        fr.addWidget(self.folder, 1)
        fr.addWidget(fb)
        b.addLayout(fr)

        n = section("s_net")
        self.lab["proxy"] = QLabel()
        self.lab["proxy"].setObjectName("muted")
        n.addWidget(self.lab["proxy"])
        self.proxy = QLineEdit(cfg["proxy"])
        self.proxy.setPlaceholderText("http://127.0.0.1:10809")
        self.proxy.setLayoutDirection(Qt.LeftToRight)
        self.proxy.editingFinished.connect(lambda: self.put("proxy", self.proxy.text().strip()))
        n.addWidget(self.proxy)
        self.lab["ff_path"] = QLabel()
        self.lab["ff_path"].setObjectName("muted")
        n.addWidget(self.lab["ff_path"])
        fr2 = QHBoxLayout()
        self.ff = QLineEdit(cfg["ffmpeg"])
        self.ff.setLayoutDirection(Qt.LeftToRight)
        self.ff.setPlaceholderText("ffmpeg.exe")
        self.ff.editingFinished.connect(lambda: self.put("ffmpeg", self.ff.text().strip()))
        fb2 = IconButton("folder", 40)
        fb2.clicked.connect(self.browse_ff)
        fr2.addWidget(self.ff, 1)
        fr2.addWidget(fb2)
        n.addLayout(fr2)

        ck = section("s_cookies")
        self.lab["ck_browser"] = QLabel()
        self.lab["ck_browser"].setObjectName("muted")
        ck.addWidget(self.lab["ck_browser"])
        self.cb = Combo()
        self.cb.currentIndexChanged.connect(lambda _: self.put("cookies_browser", self.cb.currentData() or ""))
        ck.addWidget(self.cb)
        self.lab["ck_file"] = QLabel()
        self.lab["ck_file"].setObjectName("muted")
        ck.addWidget(self.lab["ck_file"])
        fr3 = QHBoxLayout()
        self.ckf = QLineEdit(cfg["cookies_file"])
        self.ckf.setLayoutDirection(Qt.LeftToRight)
        self.ckf.setPlaceholderText("cookies.txt")
        self.ckf.editingFinished.connect(lambda: self.put("cookies_file", self.ckf.text().strip()))
        fb3 = IconButton("folder", 40)
        fb3.clicked.connect(self.browse_ck)
        fr3.addWidget(self.ckf, 1)
        fr3.addWidget(fb3)
        ck.addLayout(fr3)
        self.lab["ck_hint"] = QLabel()
        self.lab["ck_hint"].setObjectName("small")
        self.lab["ck_hint"].setWordWrap(True)
        ck.addWidget(self.lab["ck_hint"])

        ab, al = card(QHBoxLayout, (18, 16, 18, 16), 14)
        al.addWidget(Logo(44))
        col = QVBoxLayout()
        col.setSpacing(2)
        nm = QLabel(APP_NAME)
        nm.setObjectName("h2")
        self.ver = QLabel()
        self.ver.setObjectName("muted")
        col.addWidget(nm)
        col.addWidget(self.ver)
        al.addLayout(col, 1)
        for k, u in LINKS.items():
            al.addWidget(SocialButton(k, u))
        v.addWidget(ab)
        v.addStretch()
        sc.setWidget(holder)
        outer.addWidget(sc)
        self.retranslate()

    def put(self, key, val, side=None):
        self.win.cfg[key] = val
        save_settings(self.win.cfg)
        if side:
            side(val)

    def pick_accent(self, n):
        self.win.cfg["accent"] = n
        for s in self.sw:
            s.sel = s.name == n
        self.win.apply_theme()

    def browse(self):
        d = QFileDialog.getExistingDirectory(self, tr("def_folder"), self.folder.text())
        if d:
            self.folder.setText(d)
            self.put("folder", d)

    def browse_ck(self):
        f, _ = QFileDialog.getOpenFileName(self, "cookies.txt", "", "cookies (*.txt);;All (*)")
        if f:
            self.ckf.setText(f)
            self.put("cookies_file", f)

    def browse_ff(self):
        f, _ = QFileDialog.getOpenFileName(self, "ffmpeg", "", "ffmpeg (ffmpeg.exe ffmpeg);;All (*)")
        if f:
            self.ff.setText(f)
            self.put("ffmpeg", f)

    def retranslate(self):
        cur = self.win.cfg.get("cookies_browser", "")
        self.cb.blockSignals(True)
        self.cb.clear()
        self.cb.addItem(tr("ck_none"), "")
        for t, d in (("Chrome", "chrome"), ("Edge", "edge"), ("Firefox", "firefox"), ("Brave", "brave"), ("Opera", "opera")):
            self.cb.addItem(t, d)
        self.cb.setCurrentIndex(max(0, self.cb.findData(cur)))
        self.cb.blockSignals(False)
        for k, t in self.cards.items():
            t.setText(tr(k))
        for k, l in self.lab.items():
            l.setText(tr(k))
        self.ver.setText(f"{tr('version')} {num(VERSION)}   ·   {tr('credit')}")


# ================================================================ main window
class MainWindow(QWidget):
    def __init__(self, cfg, mgr):
        super().__init__()
        self.cfg, self.mgr, self.jobs = cfg, mgr, []
        self.quitting, self.tray_hint, self.tray = False, False, None
        self.last_clip, self.seen_shutdown, self._link_t = "", False, 0.0
        self.setWindowTitle(APP_NAME)
        self.setWindowIcon(logo_icon())
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.Window)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setAcceptDrops(True)
        self.resize(1060, 680)
        self.setMinimumSize(940, 600)

        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        self.root = Root()
        self.root.set_animated(bool(cfg.get("anim_bg", True)))
        outer.addWidget(self.root)
        rl = QHBoxLayout(self.root)
        rl.setContentsMargins(0, 0, 0, 0)
        rl.setSpacing(0)

        # ---- sidebar
        side = QFrame()
        side.setObjectName("side")
        side.setFixedWidth(220)
        sl = QVBoxLayout(side)
        sl.setContentsMargins(16, 18, 16, 14)
        sl.setSpacing(6)
        head = QHBoxLayout()
        head.setSpacing(10)
        head.addWidget(Logo(34))
        self.brand = QLabel()
        self.brand.setObjectName("brand")
        head.addWidget(self.brand, 1)
        sl.addLayout(head)
        sl.addSpacing(18)
        self.navs = []
        for i, (icon, key) in enumerate((("download", "nav_downloads"), ("queue", "nav_queue"),
                                         ("speed", "nav_speed"), ("wifi", "nav_multi"), ("video", "nav_youtube"),
                                         ("settings", "nav_settings"))):
            b = NavButton(icon, key)
            b.clicked.connect(lambda _=False, i=i: self.goto(i, user=True))
            self.navs.append(b)
            sl.addWidget(b)
        sl.addStretch()
        sc, scl = card(QHBoxLayout, (12, 10, 12, 10), 10)
        scl.addWidget(Glyph("speed", 34))
        sv = QVBoxLayout()
        sv.setSpacing(0)
        self.sp_cap = QLabel()
        self.sp_cap.setObjectName("small")
        self.sp_val = ClickLabel("0 B/s")
        self.sp_val.setObjectName("name")
        self.sp_val.setLayoutDirection(Qt.LeftToRight)
        self.sp_val.clicked.connect(lambda: self.open_chart(None))
        sv.addWidget(self.sp_cap)
        sv.addWidget(self.sp_val)
        scl.addLayout(sv, 1)
        sc.setCursor(Qt.PointingHandCursor)
        sl.addWidget(sc)
        sl.addSpacing(8)
        soc = QHBoxLayout()
        soc.setSpacing(0)
        for k, u in LINKS.items():
            soc.addWidget(SocialButton(k, u))
        soc.addStretch()
        sl.addLayout(soc)
        self.credit = QLabel()
        self.credit.setObjectName("small")
        sl.addWidget(self.credit)
        rl.addWidget(side)

        # ---- content
        content = QVBoxLayout()
        content.setContentsMargins(6, 14, 22, 8)
        content.setSpacing(12)
        top = QHBoxLayout()
        top.setSpacing(4)
        self.title = QLabel()
        self.title.setObjectName("h1")
        top.addWidget(self.title)
        top.addStretch()
        self.b_lang = QPushButton()
        self.b_lang.setObjectName("pill")
        self.b_lang.setCursor(Qt.PointingHandCursor)
        self.b_lang.clicked.connect(self.toggle_lang)
        self.b_theme = IconButton("sun", 34)
        self.b_theme.clicked.connect(self.toggle_theme)
        self.b_min = IconButton("min", 34)
        self.b_min.clicked.connect(self.to_tray)
        self.b_close = IconButton("close", 34, danger=True)
        self.b_close.clicked.connect(self.close)
        top.addWidget(self.b_lang)
        top.addSpacing(6)
        for b in (self.b_theme, self.b_min, self.b_close):
            top.addWidget(b)
        content.addLayout(top)
        self.stack = QStackedWidget()
        self.p_dl, self.p_q = DownloadsPage(self), QueuePage(self)
        self.p_st, self.p_ml = SpeedTestPage(self), MultiLinkPage(self)
        self.p_yt, self.p_set = YouTubePage(self), SettingsPage(self)
        self.pages = [self.p_dl, self.p_q, self.p_st, self.p_ml, self.p_yt, self.p_set]
        for p in self.pages:
            self.stack.addWidget(p)
        content.addWidget(self.stack, 1)
        foot = QHBoxLayout()
        self.status = QLabel()
        self.status.setObjectName("small")
        foot.addWidget(self.status)
        foot.addStretch()
        foot.addWidget(QSizeGrip(self))
        content.addLayout(foot)
        rl.addLayout(content, 1)

        self.toast = Toast(self.root)
        self.toast.action.connect(self.toast_action)
        self.toast_urls = []
        sh = QShortcut(QKeySequence.StandardKey.Paste, self)
        sh.activated.connect(self.paste_shortcut)
        QApplication.clipboard().dataChanged.connect(self.clip_changed)

        self.setup_tray()
        if cfg.get("multi_on"):
            self.p_ml.refresh(True)
        self.goto(0)
        self.retranslate()
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.tick)
        self.timer.start(500)

    # ---------------------------------------------------------- helpers
    def spawn(self, fn, cb):
        j = Job(fn)
        self.jobs.append(j)
        j.done.connect(cb)
        j.finished.connect(lambda j=j: self.jobs.remove(j) if j in self.jobs else None)
        j.start()
        return j

    def changeEvent(self, e):
        super().changeEvent(e)
        if e.type() == QEvent.ActivationChange:
            self.root.set_paused(not self.isActiveWindow())

    def mousePressEvent(self, e):
        if e.button() == Qt.LeftButton and e.position().y() < 64 and self.windowHandle():
            self.windowHandle().startSystemMove()

    def goto(self, i, user=False):
        if i == 4 and user and self.stack.currentIndex() != 4:
            Notice(self, tr("vpn_t"), tr("vpn_s")).exec()
        changed = self.stack.currentIndex() != i
        self.stack.setCurrentIndex(i)
        if changed:
            fade_in(self.stack.currentWidget(), 200)
        for n, b in enumerate(self.navs):
            b.setChecked(n == i)
        self.title.setText(tr(self.navs[i].key))
        if i == 3:
            self.p_ml.refresh(True)
        if i == 4:
            self.p_yt.check_tools()

    def retranslate(self):
        self.brand.setText(tr("brand"))
        for b in self.navs:
            b.setText(tr(b.key))
            b.update()
        self.title.setText(tr(self.navs[self.stack.currentIndex()].key))
        self.b_lang.setText(tr("other_lang"))
        self.b_theme.set_kind("sun" if P["mode"] == "dark" else "moon")
        self.b_theme.setToolTip(tr("theme"))
        self.b_min.setToolTip(tr("minimize"))
        self.b_close.setToolTip(tr("close"))
        self.sp_cap.setText(tr("speed"))
        self.credit.setText(tr("credit"))
        self.sp_val.setToolTip(tr("a_chart"))
        for p in self.pages:
            p.retranslate()
        if self.tray is not None:
            self.a_show.setText(tr("tray_show")); self.a_pause.setText(tr("pause_all"))
            self.a_resume.setText(tr("start_all")); self.a_quit.setText(tr("quit"))

    def toggle_lang(self):
        ST["lang"] = "en" if is_fa() else "fa"
        self.cfg["lang"] = ST["lang"]
        save_settings(self.cfg)
        QApplication.setLayoutDirection(Qt.RightToLeft if is_fa() else Qt.LeftToRight)
        QApplication.instance().setStyleSheet(build_qss())
        self.retranslate()
        self.repaint_all()

    def toggle_theme(self):
        self.cfg["theme"] = "light" if self.cfg["theme"] == "dark" else "dark"
        self.apply_theme()

    def apply_theme(self):
        set_theme(self.cfg["theme"], self.cfg["accent"])
        save_settings(self.cfg)
        QApplication.instance().setStyleSheet(build_qss())
        self.retranslate()
        self.repaint_all()

    def repaint_all(self):
        for w in self.findChildren(QWidget):
            w.update()

    # ---------------------------------------------------------- tray
    def setup_tray(self):
        if not QSystemTrayIcon.isSystemTrayAvailable():
            return
        self.tray = QSystemTrayIcon(logo_icon(), self)
        self.tray.setToolTip(APP_NAME)
        m = QMenu()
        self.a_show, self.a_pause, self.a_resume, self.a_quit = QAction(self), QAction(self), QAction(self), QAction(self)
        self.a_show.triggered.connect(self.restore_window)
        self.a_pause.triggered.connect(self.mgr.pause_all)
        self.a_resume.triggered.connect(self.mgr.resume_all)
        self.a_quit.triggered.connect(self.quit_app)
        for a in (self.a_show, self.a_pause, self.a_resume):
            m.addAction(a)
        m.addSeparator()
        m.addAction(self.a_quit)
        self.tray_menu = m
        self.tray.setContextMenu(m)
        self.tray.activated.connect(self.on_tray)
        self.tray.show()

    def on_tray(self, reason):
        if reason in (QSystemTrayIcon.Trigger, QSystemTrayIcon.DoubleClick):
            self.to_tray() if self.isVisible() else self.restore_window()

    def to_tray(self):
        if self.tray is None:
            self.showMinimized()
            return
        self.hide()
        if not self.tray_hint:
            self.tray_hint = True
            self.tray.showMessage(APP_NAME, tr("tray_msg"), QSystemTrayIcon.Information, 2500)

    def restore_window(self):
        self.showNormal()
        self.raise_()
        self.activateWindow()

    def quit_app(self):
        self.quitting = True
        self.close()

    def closeEvent(self, e):
        if self.cfg["close_tray"] and not self.quitting and self.tray is not None:
            e.ignore()
            self.to_tray()
            return
        if self.tray is not None:
            self.tray.hide()
        e.accept()
        QApplication.quit()

    # ---------------------------------------------------------- adding links
    def paste_shortcut(self):
        w = QApplication.focusWidget()
        if isinstance(w, (QLineEdit, QPlainTextEdit)):
            w.paste()
            return
        urls = extract_urls(QApplication.clipboard().text())
        if urls:
            self.request_add(urls)

    def dragEnterEvent(self, e):
        if e.mimeData().hasUrls() or e.mimeData().hasText():
            e.acceptProposedAction()

    def dropEvent(self, e):
        md, urls = e.mimeData(), []
        for u in md.urls():
            s = u.toString()
            if s.lower().startswith("http"):
                urls.append(s)
        urls += [u for u in extract_urls(md.text()) if u not in urls]
        if urls:
            self.request_add(urls)

    def request_add(self, urls):
        if not self.cfg["ask_loc"] and os.path.isdir(self.cfg["folder"]):
            self.mgr.add_http(urls, self.cfg["folder"])
            self.toast.show_msg(tr("t_added", n=len(urls)))
            self.goto(0)
        else:
            self.new_download("\n".join(urls))

    def new_download(self, text=None):
        if text is None:
            text = "\n".join(extract_urls(QApplication.clipboard().text()))
        d = AddDialog(self, text)
        if d.exec() != QDialog.Accepted:
            return
        self.cfg["folder"] = d.folder_path
        self.cfg["ask_loc"] = not d.t_rem.isChecked()
        save_settings(self.cfg)
        self.mgr.add_http(d.urls, d.folder_path, conns=d.conns.val if d.conns.val != self.cfg["conns"] else 0,
                          user=d.user.text() if d.t_login.isChecked() else "",
                          pwd=d.pwd.text() if d.t_login.isChecked() else "", start=d.t_start.isChecked())
        self.p_set.folder.setText(d.folder_path)
        self.toast.show_msg(tr("t_added", n=len(d.urls)))
        self.goto(0)

    def clip_changed(self):
        if not self.cfg["clip"] or not self.isVisible():
            return
        txt = QApplication.clipboard().text()
        urls = [u for u in extract_urls(txt) if os.path.splitext(u.split("?")[0])[1].lower() in ALL_EXT]
        if urls and txt != self.last_clip:
            self.last_clip, self.toast_urls = txt, urls
            self.toast.show_msg(tr("t_link"), tr("t_dl"))

    def toast_action(self):
        if self.toast_urls:
            self.request_add(self.toast_urls)

    # ---------------------------------------------------------- misc actions
    def open_file(self, it):
        if it.path and os.path.exists(it.path):
            QDesktopServices.openUrl(QUrl.fromLocalFile(it.path))

    def open_folder(self, it):
        p = it.path or it.dir
        if not p:
            return
        if IS_WIN and os.path.exists(p):
            subprocess.Popen(f'explorer /select,"{os.path.normpath(p)}"')
        else:
            QDesktopServices.openUrl(QUrl.fromLocalFile(os.path.dirname(p) if os.path.isfile(p) else p))

    def open_chart(self, item):
        ChartDialog(self, item).exec()

    # ---------------------------------------------------------- tick
    def tick(self):
        m = self.mgr
        m.tick()
        while m.events:
            kind, it = m.events.popleft()
            if kind == "done" and self.cfg["notify"] and self.tray is not None:
                self.tray.showMessage(tr("t_done"), it.name, QSystemTrayIcon.Information, 3500)
            elif kind == "shutdown":
                self.do_shutdown()
        if self.isVisible():
            cur = self.stack.currentIndex()
            if cur == 0:
                self.p_dl.sync()
            elif cur == 3:
                self.p_ml.sync()
            elif cur == 1:
                self.p_q.sync()
                for r in self.p_q.rows:
                    r.refresh()
            self.sp_val.setText(num(fmt_speed(m.gspeed)) if m.gspeed > 1 else "0 B/s")
            act = sum(1 for i in m.items if i.state in ACTIVE)
            done = sum(1 for i in m.items if i.state == "completed")
            self.status.setText(f"{tr('f_active')}: {num(act)}     {tr('f_done')}: {num(done)}")
        if self.cfg.get("multi_on") and time.time() - self._link_t > 6:
            self._link_t = time.time()
            self.p_ml.refresh(False)
        if self.tray is not None:
            self.tray.setToolTip(f"{APP_NAME}  ·  {num(fmt_speed(m.gspeed)) if m.gspeed > 1 else '0 B/s'}")

    def apply_links(self):
        self.mgr.eng.set_links(self.p_ml.infos, self.cfg.get("multi_links", {}))

    def do_shutdown(self):
        self.restore_window()
        if ShutdownDialog(self).exec() == QDialog.Accepted:
            self.mgr.save()
            if IS_WIN:
                subprocess.Popen(["shutdown", "/s", "/t", "5"])
            else:
                subprocess.Popen(["shutdown", "-h", "now"])
            QApplication.quit()


def single_instance():
    name = "SenpaiDownloader-LSenpaiL"
    s = QLocalSocket()
    s.connectToServer(name)
    if s.waitForConnected(300):
        s.write(b"show")
        s.flush()
        s.waitForBytesWritten(500)
        s.disconnectFromServer()
        return None
    QLocalServer.removeServer(name)
    srv = QLocalServer()
    srv.listen(name)
    return srv


def main():
    app = QApplication(sys.argv)
    app.setApplicationName(APP_NAME)
    app.setQuitOnLastWindowClosed(False)
    srv = single_instance()
    if srv is None:
        return
    load_fonts()
    cfg = load_settings()
    ST["lang"] = cfg["lang"] if cfg["lang"] in ("en", "fa") else "en"
    set_theme(cfg["theme"], cfg["accent"])
    QApplication.setLayoutDirection(Qt.RightToLeft if is_fa() else Qt.LeftToRight)
    app.setFont(ui_font(13))
    app.setStyleSheet(build_qss())
    app.setWindowIcon(logo_icon())

    mgr = Manager(cfg)
    app.aboutToQuit.connect(mgr.shutdown)
    win = MainWindow(cfg, mgr)

    def on_conn():
        c = srv.nextPendingConnection()
        if c:
            c.waitForReadyRead(200)
            c.readAll()
            c.disconnectFromServer()
        win.restore_window()

    srv.newConnection.connect(on_conn)
    win.srv = srv
    from PySide6.QtGui import QGuiApplication
    geo = QGuiApplication.primaryScreen().availableGeometry()
    win.move(geo.center().x() - win.width() // 2, geo.center().y() - win.height() // 2)
    if "--minimized" in sys.argv and cfg.get("start_min") and win.tray is not None:
        pass  # started with Windows: stay in the tray
    else:
        win.setWindowOpacity(0.0)
        win.show()
        win.fade = QPropertyAnimation(win, b"windowOpacity")
        win.fade.setDuration(240)
        win.fade.setStartValue(0.0)
        win.fade.setEndValue(1.0)
        win.fade.setEasingCurve(QEasingCurve.OutCubic)
        win.fade.start()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
