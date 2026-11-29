"""
Senpai Downloader - UI kit (theme, fonts, strings, icons, widgets).
by LSenpaiL  -  github.com/LSenpaiL
"""
import os, sys, math, time, random

from PySide6.QtCore import (Qt, QTimer, QPointF, QRectF, QUrl, QByteArray, Signal, QSize,
                            QPropertyAnimation, QEasingCurve)
from PySide6.QtGui import (QPainter, QColor, QPen, QBrush, QLinearGradient, QRadialGradient, QFont,
                           QDesktopServices, QPainterPath, QFontDatabase, QPixmap, QIcon, QPolygonF,
                           QFontMetrics)
from PySide6.QtWidgets import (QWidget, QFrame, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
                               QDialog, QComboBox, QAbstractButton, QButtonGroup, QGraphicsOpacityEffect)

try:
    from PySide6.QtSvg import QSvgRenderer
except Exception:  # pragma: no cover
    QSvgRenderer = None

APP_NAME = "Senpai Downloader"
VERSION = "1.0.0"
AUTHOR = "LSenpaiL"
LINKS = {"github": "https://github.com/LSenpaiL", "telegram": "https://t.me/LSenpaiL",
         "instagram": "https://instagram.com/LSenpaiL"}

ST = {"lang": "en"}
FA_DIGITS = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")


def res(*parts):
    base = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base, *parts)


def is_fa():
    return ST["lang"] == "fa"


def num(x):
    s = str(x)
    return s.translate(FA_DIGITS) if is_fa() else s


# ================================================================ strings
S = {
    "brand": ("Senpai Downloader", "سنپای دانلودر"),
    "nav_downloads": ("Downloads", "دانلودها"), "nav_queue": ("Queue manager", "مدیریت صف"),
    "nav_youtube": ("Video & Music", "ویدیو و موزیک"), "nav_settings": ("Settings", "تنظیمات"),
    "new_dl": ("New download", "دانلود جدید"),
    "f_all": ("All", "همه"), "f_active": ("Active", "در حال دانلود"),
    "f_queued": ("Queued", "در صف"), "f_done": ("Completed", "تکمیل‌شده"),
    "search": ("Search downloads", "جستجو در دانلودها"),
    "st_starting": ("Starting…", "در حال شروع…"), "st_downloading": ("Downloading", "در حال دانلود"),
    "st_waiting": ("Waiting for network…", "در انتظار اینترنت…"), "st_paused": ("Paused", "متوقف‌شده"),
    "st_queued": ("Queued", "در صف"), "st_completed": ("Completed", "تکمیل شد"),
    "st_error": ("Error", "خطا"), "st_processing": ("Processing…", "در حال پردازش…"),
    "left": ("left", "مانده"), "of": ("of", "از"),
    "a_pause": ("Pause", "توقف"), "a_resume": ("Resume", "ادامه"), "a_cancel": ("Cancel", "لغو"),
    "a_open": ("Open file", "باز کردن فایل"), "a_folder": ("Show in folder", "نمایش در پوشه"),
    "a_remove": ("Remove from list", "حذف از لیست"), "a_delete": ("Delete file from disk", "حذف فایل از دیسک"),
    "a_copy": ("Copy link", "کپی لینک"), "a_chart": ("Show speed graph", "نمایش نمودار سرعت"),
    "empty_t": ("No downloads yet", "هنوز دانلودی نیست"),
    "empty_s": ("Press Ctrl+V or drop links here", "برای افزودن لینک Ctrl+V بزنید یا لینک را اینجا رها کنید"),
    "add_links": ("Paste links here, one per line", "لینک‌ها را اینجا بچسبانید، هر خط یک لینک"),
    "links_n": ("{n} links", "{n} لینک"), "save_to": ("Save to", "ذخیره در"),
    "remember": ("Remember this folder, don't ask again", "این پوشه را به خاطر بسپار، دیگر نپرس"),
    "login_req": ("Login required", "نیاز به نام کاربری و رمز"), "user": ("Username", "نام کاربری"),
    "pwd": ("Password", "رمز عبور"), "conns": ("Connections", "تعداد اتصال"),
    "start_now": ("Start immediately", "شروع فوری"), "add": ("Add", "افزودن"),
    "cancel": ("Cancel", "انصراف"), "save": ("Save", "ذخیره"), "ok": ("OK", "تأیید"),
    "no_links": ("No valid links found.", "لینک معتبری پیدا نشد."),
    "bad_folder": ("Choose a valid folder.", "یک پوشه‌ی معتبر انتخاب کنید."),
    "q_title": ("Queue manager", "مدیریت صف"), "q_ctrl": ("Queue options", "تنظیمات صف"),
    "q_run": ("Queue is running", "صف فعال است"), "q_max": ("Simultaneous downloads", "دانلود همزمان"),
    "q_conns": ("Connections per file", "اتصال برای هر فایل"), "q_limit": ("Speed limit", "محدودیت سرعت"),
    "q_sched": ("Start queue at", "شروع صف در ساعت"), "q_shut": ("Shut down PC when finished", "خاموش شدن سیستم پس از اتمام"),
    "q_retry": ("Retry forever on errors", "تلاش مجدد بی‌نهایت"),
    "q_cat": ("Sort finished files into category folders", "دسته‌بندی فایل‌ها در پوشه‌های جدا"),
    "q_list": ("Queue order", "ترتیب صف"), "q_empty": ("The queue is empty", "صف خالی است"),
    "m_up": ("Move up", "بالاتر"), "m_down": ("Move down", "پایین‌تر"),
    "m_top": ("Move to top", "به ابتدا"), "m_bottom": ("Move to end", "به انتها"),
    "start_all": ("Start all", "شروع همه"), "pause_all": ("Pause all", "توقف همه"),
    "clear_done": ("Clear completed", "پاک کردن تکمیل‌شده‌ها"),
    "sd_title": ("Shutting down", "خاموش شدن"),
    "sd_text": ("All downloads finished. The computer will shut down in {s} seconds.",
                "همه‌ی دانلودها تمام شد. سیستم تا {s} ثانیه‌ی دیگر خاموش می‌شود."),
    "unlimited": ("Unlimited", "نامحدود"),
    "yt_title": ("Video & Music downloader", "دانلودر ویدیو و موزیک"),
    "yt_ph": ("Paste a link: YouTube, Instagram, TikTok, SoundCloud…", "لینک را بچسبانید: یوتیوب، اینستاگرام، تیک‌تاک، ساندکلود…"),
    "fetch": ("Fetch", "دریافت"), "fetching": ("Reading the link…", "در حال خواندن لینک…"),
    "vpn_t": ("Turn on your VPN", "VPN را روشن کنید"),
    "vpn_s": ("To download from YouTube, Instagram and similar sites, please turn on your VPN first.",
              "برای دانلود از یوتیوب، اینستاگرام و سایت‌های مشابه، لطفاً ابتدا VPN خود را روشن کنید."),
    "vpn_ok": ("Got it", "متوجه شدم"),
    "m_video": ("Video", "ویدیو"), "m_audio": ("Audio", "صدا"), "quality": ("Quality", "کیفیت"),
    "container": ("Format", "فرمت"), "best": ("Best available", "بهترین کیفیت موجود"),
    "a_fmt": ("Audio format", "فرمت صدا"), "bitrate": ("Bitrate", "کیفیت صدا"),
    "orig": ("Original", "اصلی"), "pl_all": ("Download the whole playlist ({n} videos)", "دانلود کل پلی‌لیست ({n} ویدیو)"),
    "yt_dl": ("Download", "دانلود"), "est": ("About", "حدود"),
    "ff_missing": ("FFmpeg is not installed. It is needed to merge HD video and convert audio.",
                   "FFmpeg نصب نیست. برای ترکیب ویدیوی HD و تبدیل فرمت صدا لازم است."),
    "ff_hint": ("Install it with:  winget install Gyan.FFmpeg  then restart the app.",
                "با این دستور نصب کنید:  winget install Gyan.FFmpeg  و برنامه را دوباره باز کنید."),
    "ff_get": ("Get FFmpeg", "دریافت FFmpeg"), "ff_loc": ("Locate…", "انتخاب فایل…"),
    "ytdlp_missing": ("yt-dlp is not installed.  pip install yt-dlp", "yt-dlp نصب نیست.  pip install yt-dlp"),
    "yt_err": ("Could not read this link.", "خواندن این لینک ممکن نشد."),
    "yt_added": ("Added to downloads", "به دانلودها اضافه شد"),
    "s_general": ("General", "عمومی"), "s_behavior": ("Behavior", "رفتار برنامه"), "s_net": ("Network", "شبکه"),
    "accent": ("Accent color", "رنگ تم"), "startup": ("Start with Windows", "اجرا همراه ویندوز"),
    "start_min": ("Start minimized in tray", "شروع در حالت tray"),
    "close_tray": ("Keep running in tray when closed", "با بستن پنجره، در tray بماند"),
    "notify": ("Notify when a download finishes", "اعلان پس از اتمام دانلود"),
    "clip": ("Detect copied links", "تشخیص لینک‌های کپی‌شده"),
    "resume_start": ("Resume unfinished downloads on startup", "ادامه‌ی دانلودهای نیمه‌کاره هنگام اجرا"),
    "ask_loc": ("Ask where to save each time", "هر بار محل ذخیره را بپرس"),
    "def_folder": ("Default download folder", "پوشه‌ی پیش‌فرض دانلود"),
    "proxy": ("Proxy (optional)", "پروکسی (اختیاری)"), "ff_path": ("FFmpeg location", "مسیر FFmpeg"),
    "credit": ("by LSenpaiL", "ساخته‌ی LSenpaiL"), "version": ("Version", "نسخه"),
    "tray_show": ("Show window", "نمایش پنجره"), "tray_msg": ("Still running in the tray.", "برنامه در tray در حال اجراست."),
    "quit": ("Quit", "خروج"), "theme": ("Switch theme", "تغییر تم"), "minimize": ("Minimize to tray", "مینیمایز به tray"),
    "close": ("Close", "بستن"), "settings": ("Settings", "تنظیمات"),
    "other_lang": ("فارسی", "English"),
    "t_added": ("{n} added", "{n} دانلود اضافه شد"), "t_link": ("Link copied. Download it?", "لینک کپی شد. دانلود شود؟"),
    "t_dl": ("Download", "دانلود"), "t_done": ("Download finished", "دانلود تمام شد"),
    "c_all": ("All downloads", "همه‌ی دانلودها"), "c_peak": ("Peak", "بیشینه"), "c_now": ("Now", "اکنون"),
    "speed": ("Speed", "سرعت"), "browse": ("Browse", "انتخاب پوشه"),
    "e_http": ("Server error {c}", "خطای سرور {c}"), "e_login": ("Wrong login or login required", "نام کاربری یا رمز اشتباه است"),
    "e_space": ("Not enough disk space", "فضای دیسک کافی نیست"), "e_range": ("Server stopped supporting resume", "سرور از ادامه‌ی دانلود پشتیبانی نکرد"),
    "e_disk": ("Disk error", "خطای دیسک"), "e_net": ("Network error", "خطای شبکه"),
    "e_ytdlp": ("yt-dlp is not installed", "yt-dlp نصب نیست"), "e_other": ("Error", "خطا"),
    "nav_speed": ("Speed test", "تست سرعت"), "anim_bg": ("Animated background", "پس‌زمینه‌ی متحرک"),
    "st_start": ("Start test", "شروع تست"), "st_stop": ("Stop", "توقف تست"),
    "st_server": ("Test server", "سرور تست"), "st_auto": ("Auto (best Iranian server)", "خودکار (بهترین سرور ایران)"),
    "st_custom": ("Custom link…", "لینک دلخواه…"), "st_link_ph": ("Paste a direct file link", "لینک مستقیم فایل را بچسبانید"),
    "st_dur": ("Duration", "مدت تست"), "st_down": ("Download", "دانلود"), "st_peak": ("Peak", "بیشینه"),
    "st_ping": ("Ping", "پینگ"), "st_srv": ("Server", "سرور"),
    "st_probe": ("Finding the best server…", "در حال پیدا کردن بهترین سرور…"),
    "st_run": ("Testing…", "در حال تست…"), "st_done": ("Test finished", "تست تمام شد"),
    "st_stopped": ("Test stopped", "تست متوقف شد"),
    "st_err": ("Could not reach a test server. Try another server or a custom link.",
               "اتصال به سرور تست ممکن نشد. سرور دیگری یا لینک دلخواه را امتحان کنید."),
    "st_note": ("Measured over your direct connection, without the proxy.",
                "با اتصال مستقیم شما و بدون پروکسی اندازه‌گیری می‌شود."),
    "st_hint": ("Press Start to measure your download speed.", "برای اندازه‌گیری سرعت دانلود، شروع را بزنید."),
    "st_secs": ("s", "ثانیه"), "st_avg": ("Average", "میانگین"),
    "pf_more": ("+1800 more sites", "و بیش از ۱۸۰۰ سایت دیگر"),
    "drm": ("This service uses DRM-protected content (Spotify, Netflix, …) and can't be downloaded.",
            "این سرویس محتوای محافظت‌شده با DRM دارد (مثل اسپاتیفای و نتفلیکس) و قابل دانلود نیست."),
    "yt_login": ("This content may need a login. Pick your browser in Settings, under Logins.",
                 "این محتوا ممکن است نیاز به ورود به حساب داشته باشد. در تنظیمات، بخش ورود به حساب، مرورگر خود را انتخاب کنید."),
    "s_cookies": ("Logins (Instagram and others)", "ورود به حساب (اینستاگرام و ...)"),
    "ck_browser": ("Use cookies from browser", "استفاده از کوکی مرورگر"), "ck_none": ("None", "هیچ‌کدام"),
    "ck_file": ("Cookies file (cookies.txt)", "فایل کوکی (cookies.txt)"),
    "ck_hint": ("Log in to the site in your browser first. Firefox is the most reliable.",
                "ابتدا در مرورگر وارد سایت شوید. Firefox پایدارترین گزینه است."),
    "nav_multi": ("Multi-connection", "اتصال چندگانه"),
    "ml_title": ("Combine connections", "ترکیب اتصال‌ها"),
    "ml_desc": ("Every download uses all selected connections at the same time. If one drops, the others keep going automatically.",
                "هر دانلود همزمان از همه‌ی اتصال‌های انتخاب‌شده استفاده میکند. اگر یکی قطع شود، بقیه خودکار ادامه میدهند."),
    "ml_use": ("Use all selected connections together", "استفاده‌ی همزمان از همه‌ی اتصال‌های انتخاب‌شده"),
    "ml_links": ("Available connections", "اتصال‌های موجود"),
    "ml_none": ("No active network connection found.", "اتصال شبکه‌ی فعالی پیدا نشد."),
    "ml_wifi": ("Wi-Fi adapters", "کارت‌های وای‌فای"),
    "ml_connect": ("Connect", "اتصال"), "ml_add": ("Add network…", "افزودن شبکه…"),
    "ml_notconn": ("Not connected", "متصل نیست"), "ml_ssid": ("Network name (SSID)", "نام شبکه (SSID)"),
    "ml_scan": ("Scan", "جستجو"), "ml_adapter": ("Adapter", "کارت شبکه"),
    "ml_hint": ("One Wi-Fi adapter can join one network at a time. To combine several Wi-Fi networks, plug in a USB Wi-Fi adapter for each one. Cable, USB tethering from a phone and mobile hotspots can be combined too.",
                "هر کارت وای‌فای فقط به یک شبکه وصل میشود. برای ترکیب چند وای‌فای، برای هر شبکه یک کارت وای‌فای USB جدا وصل کنید. اتصال کابلی، USB tethering گوشی و هات‌اسپات هم قابل ترکیب هستند."),
    "ml_sum": ("Active connections: {n}", "اتصال‌های فعال: {n}"),
    "ml_one": ("Only one connection found. Plug in another adapter to combine them.",
               "فقط یک اتصال پیدا شد. برای ترکیب، کارت شبکه‌ی دیگری وصل کنید."),
    "ml_test": ("Test this connection", "تست این اتصال"), "ml_ok": ("OK", "سالم"),
    "ml_bad": ("Not responding", "بدون پاسخ"), "ml_down": ("Disconnected", "قطع"),
    "ml_failed": ("Failed", "ناموفق"), "ml_nowifi": ("No Wi-Fi adapter found.", "کارت وای‌فایی پیدا نشد."),
    "ml_wait": ("Working…", "در حال انجام…"), "ml_done": ("Connected", "وصل شد"),
    "ml_psutil": ("Install psutil to list connections:  pip install psutil", "برای نمایش اتصال‌ها psutil را نصب کنید:  pip install psutil"),
    "kb": ("KB/s", "KB/s"), "mb": ("MB/s", "MB/s"),
}


def tr(k, **kw):
    t = S[k][1 if is_fa() else 0]
    return t.format(**{a: (num(b) if isinstance(b, int) else b) for a, b in kw.items()}) if kw else t


def err_text(code):
    key, _, arg = (code or "").partition("|")
    if key == "http":
        return tr("e_http", c=arg)
    if key == "yt":
        return arg or tr("e_other")
    return tr({"login": "e_login", "space": "e_space", "range": "e_range", "disk": "e_disk",
               "net": "e_net", "ytdlp": "e_ytdlp"}.get(key, "e_other")) + (f": {arg}" if key == "other" and arg else "")


# ================================================================ formatting
def fmt_size(n):
    n = float(n or 0)
    for u in ("B", "KB", "MB", "GB", "TB"):
        if n < 1024 or u == "TB":
            return (f"{n:.0f} {u}" if u == "B" else f"{n:.1f} {u}")
        n /= 1024


def fmt_speed(bps):
    return f"{fmt_size(bps)}/s" if bps > 0 else ""


def fmt_eta(sec):
    sec = int(sec)
    h, m, s = sec // 3600, (sec % 3600) // 60, sec % 60
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m:02d}:{s:02d}"


# ================================================================ theme / fonts
DARK = dict(bg="#0C0C0E", surface="#141416", surface2="#1C1C1F", line="#2A2A2F", text="#F2F2F3",
            muted="#85858E", ok="#4ADE80", warn="#FBBF24", bad="#FF5A66")
LIGHT = dict(bg="#F2F2F4", surface="#FFFFFF", surface2="#EEEEF1", line="#DFDFE5", text="#141416",
             muted="#6C6C76", ok="#16A34A", warn="#D98A00", bad="#E5384A")
ACCENTS = {"Sakura": ("#FF5C8A", "#FF8FAE"), "Ice": ("#2F9BFF", "#6CC4FF"),
           "Matcha": ("#2FCB7D", "#8EE6B0"), "Amber": ("#FF9F1C", "#FFCB6B")}
ON_ACCENT = "#101012"
CAT_COLORS = {"video": "#FF5C8A", "audio": "#2DD4BF", "archive": "#FFB020", "document": "#4C9BFF",
              "program": "#7BD88F", "image": "#FF8A5C", "other": "#9A9AA5"}
P = {}


def set_theme(mode, accent):
    P.clear()
    P.update(DARK if mode == "dark" else LIGHT)
    P["mode"] = mode
    P["a1"], P["a2"] = ACCENTS.get(accent, ACCENTS["Sakura"])


FONTS = {"fa": "Segoe UI", "en": "Segoe UI"}


def _load_dir(path):
    fams = []
    if os.path.isdir(path):
        for f in sorted(os.listdir(path)):
            if f.lower().endswith((".ttf", ".otf")):
                i = QFontDatabase.addApplicationFont(os.path.join(path, f))
                if i >= 0:
                    fams += [x for x in QFontDatabase.applicationFontFamilies(i) if x not in fams]
    return fams


def load_fonts():
    fa, en = _load_dir(res("fonts")), _load_dir(res("fonts", "en"))
    FONTS["fa"] = fa[0] if fa else "Segoe UI"
    FONTS["en"] = en[0] if en else FONTS["fa"]


def stack():
    a, b = (FONTS["en"], FONTS["fa"]) if not is_fa() else (FONTS["fa"], FONTS["en"])
    return [a, b, "Segoe UI", "Tahoma"]


def ui_font(px, bold=False):
    f = QFont()
    f.setFamilies(stack())
    f.setPixelSize(px)
    f.setBold(bold)
    return f


def mix(c1, c2, t):
    a, b = QColor(c1), QColor(c2)
    return QColor(int(a.red() + (b.red() - a.red()) * t), int(a.green() + (b.green() - a.green()) * t),
                  int(a.blue() + (b.blue() - a.blue()) * t))


# ================================================================ icons (24x24 box, drawn with QPainter)
def draw_icon(p, kind, col, sw=1.9):
    """Draws kind centered in a 24x24 box using colour col (QColor)."""
    pen = QPen(col, sw, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin)
    p.setPen(pen)
    p.setBrush(Qt.NoBrush)
    L = lambda a, b, c, d: p.drawLine(QPointF(a, b), QPointF(c, d))
    if kind == "download":
        L(12, 4, 12, 14); L(7.5, 10, 12, 14.5); L(16.5, 10, 12, 14.5); L(5, 19.5, 19, 19.5)
    elif kind == "queue":
        L(4, 6.5, 20, 6.5); L(4, 12, 15, 12); L(4, 17.5, 11, 17.5)
        p.setBrush(col); p.setPen(Qt.NoPen)
        p.drawPolygon(QPolygonF([QPointF(16.5, 14.5), QPointF(21, 17.5), QPointF(16.5, 20.5)]))
    elif kind == "youtube":
        p.drawRoundedRect(QRectF(3, 6, 18, 12), 4, 4)
        p.setBrush(col); p.setPen(Qt.NoPen)
        p.drawPolygon(QPolygonF([QPointF(10, 9.5), QPointF(15, 12), QPointF(10, 14.5)]))
    elif kind == "settings":
        for y, x in ((7, 9), (12, 15), (17, 8)):
            p.setPen(pen); L(4, y, 20, y)
            p.setBrush(QColor(P["surface"])); p.drawEllipse(QPointF(x, y), 2.6, 2.6)
    elif kind == "plus":
        L(12, 5, 12, 19); L(5, 12, 19, 12)
    elif kind == "close":
        L(6, 6, 18, 18); L(6, 18, 18, 6)
    elif kind == "min":
        L(6, 12, 18, 12)
    elif kind == "pause":
        p.setBrush(col); p.setPen(Qt.NoPen)
        p.drawRoundedRect(QRectF(6.5, 5, 3.8, 14), 1.4, 1.4); p.drawRoundedRect(QRectF(13.7, 5, 3.8, 14), 1.4, 1.4)
    elif kind == "play":
        p.setBrush(col); p.setPen(QPen(col, 1.6, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
        p.drawPolygon(QPolygonF([QPointF(8, 5.5), QPointF(18.5, 12), QPointF(8, 18.5)]))
    elif kind == "folder":
        path = QPainterPath()
        path.moveTo(3.5, 7.5); path.lineTo(9.5, 7.5); path.lineTo(11.5, 9.5); path.lineTo(20.5, 9.5)
        path.lineTo(20.5, 18.5); path.lineTo(3.5, 18.5); path.closeSubpath()
        p.drawPath(path)
    elif kind == "open":
        p.drawRoundedRect(QRectF(4, 5, 16, 14), 3, 3); L(9, 12, 15, 12); L(12.5, 9.5, 15, 12); L(12.5, 14.5, 15, 12)
    elif kind == "trash":
        L(4.5, 7, 19.5, 7); L(9.5, 7, 9.5, 4.5); L(14.5, 7, 14.5, 4.5); L(9.5, 4.5, 14.5, 4.5)
        p.drawRoundedRect(QRectF(6.5, 7, 11, 13), 2.2, 2.2); L(10, 11, 10, 16); L(14, 11, 14, 16)
    elif kind == "up":
        L(12, 18, 12, 6); L(7, 11, 12, 6); L(17, 11, 12, 6)
    elif kind == "down":
        L(12, 6, 12, 18); L(7, 13, 12, 18); L(17, 13, 12, 18)
    elif kind == "top":
        L(6, 5, 18, 5); L(12, 19, 12, 9); L(8, 13, 12, 9); L(16, 13, 12, 9)
    elif kind == "bottom":
        L(6, 19, 18, 19); L(12, 5, 12, 15); L(8, 11, 12, 15); L(16, 11, 12, 15)
    elif kind == "chart":
        L(4.5, 4.5, 4.5, 19.5); L(4.5, 19.5, 19.5, 19.5)
        path = QPainterPath(); path.moveTo(7.5, 15); path.lineTo(11, 10.5); path.lineTo(14, 13); path.lineTo(19, 6.5)
        p.drawPath(path)
    elif kind == "link":
        p.drawRoundedRect(QRectF(3.5, 9, 9, 6), 3, 3); p.drawRoundedRect(QRectF(11.5, 9, 9, 6), 3, 3)
    elif kind == "paste":
        p.drawRoundedRect(QRectF(5, 5.5, 14, 15), 2.5, 2.5); p.drawRoundedRect(QRectF(9, 3, 6, 4.5), 1.6, 1.6)
    elif kind == "search":
        p.drawEllipse(QPointF(11, 11), 6, 6); L(15.5, 15.5, 20, 20)
    elif kind == "moon":
        big = QPainterPath(); big.addEllipse(QPointF(12, 12), 7.5, 7.5)
        cut = QPainterPath(); cut.addEllipse(QPointF(16, 8.5), 6.5, 6.5)
        p.setPen(Qt.NoPen); p.setBrush(col); p.drawPath(big.subtracted(cut))
    elif kind == "sun":
        p.setBrush(col); p.setPen(Qt.NoPen); p.drawEllipse(QPointF(12, 12), 3.8, 3.8)
        p.setPen(QPen(col, 1.8, Qt.SolidLine, Qt.RoundCap))
        for i in range(8):
            a = math.radians(i * 45)
            L(12 + 7 * math.cos(a), 12 + 7 * math.sin(a), 12 + 9.2 * math.cos(a), 12 + 9.2 * math.sin(a))
    elif kind == "check":
        L(5, 12.5, 10, 17.5); L(10, 17.5, 19, 7)
    elif kind == "clock":
        p.drawEllipse(QPointF(12, 12), 8, 8); L(12, 7.5, 12, 12); L(12, 12, 15.5, 14)
    elif kind == "power":
        p.drawArc(QRectF(5.5, 6, 13, 13), 125 * 16, 290 * 16); L(12, 3.5, 12, 11)
    elif kind == "refresh":
        p.drawArc(QRectF(5, 5, 14, 14), 40 * 16, 280 * 16)
        p.setBrush(col); p.setPen(Qt.NoPen)
        p.drawPolygon(QPolygonF([QPointF(19, 3.5), QPointF(19.5, 9.5), QPointF(13.5, 8)]))
    elif kind == "globe":
        p.drawEllipse(QPointF(12, 12), 8.5, 8.5); p.drawEllipse(QPointF(12, 12), 3.8, 8.5); L(3.5, 12, 20.5, 12)
    elif kind == "speed":
        p.drawArc(QRectF(3.5, 5.5, 17, 17), 0, 180 * 16); L(12, 14, 16, 9.5)
    elif kind == "video":
        p.drawRoundedRect(QRectF(4, 6, 16, 12), 3, 3)
        p.setBrush(col); p.setPen(Qt.NoPen)
        p.drawPolygon(QPolygonF([QPointF(10.5, 9.5), QPointF(14.5, 12), QPointF(10.5, 14.5)]))
    elif kind == "audio":
        L(9.5, 17, 9.5, 6.5); L(9.5, 6.5, 17, 5); L(17, 5, 17, 15.5)
        p.setBrush(col); p.drawEllipse(QPointF(7.5, 17), 2.4, 2.4); p.drawEllipse(QPointF(15, 15.5), 2.4, 2.4)
    elif kind == "archive":
        p.drawRoundedRect(QRectF(5, 4, 14, 16), 2.5, 2.5); L(12, 4, 12, 9)
        for y in (9, 12.5, 16):
            L(10.5, y, 13.5, y)
    elif kind == "document":
        p.drawRoundedRect(QRectF(5.5, 3.5, 13, 17), 2.5, 2.5); L(9, 9, 15, 9); L(9, 12.5, 15, 12.5); L(9, 16, 13, 16)
    elif kind == "program":
        p.drawRoundedRect(QRectF(3.5, 5, 17, 14), 2.5, 2.5); L(3.5, 9, 20.5, 9); L(7.5, 13, 10.5, 15); L(10.5, 15, 7.5, 17)
    elif kind == "image":
        p.drawRoundedRect(QRectF(4, 5, 16, 14), 3, 3)
        p.setBrush(col); p.drawEllipse(QPointF(9, 10), 1.6, 1.6)
        path = QPainterPath(); path.moveTo(5, 17); path.lineTo(10.5, 12.5); path.lineTo(14, 15.5); path.lineTo(16, 14); path.lineTo(19.5, 17.5)
        p.setBrush(Qt.NoBrush); p.drawPath(path)
    elif kind == "wifi":
        for r in (4.5, 8.2, 11.8):
            p.drawArc(QRectF(12 - r, 17.6 - r, 2 * r, 2 * r), 48 * 16, 84 * 16)
        p.setBrush(col); p.setPen(Qt.NoPen); p.drawEllipse(QPointF(12, 17.8), 1.5, 1.5)
    elif kind == "instagram":
        p.drawRoundedRect(QRectF(3.5, 3.5, 17, 17), 5.2, 5.2); p.drawEllipse(QPointF(12, 12), 4.1, 4.1)
        p.setBrush(col); p.setPen(Qt.NoPen); p.drawEllipse(QPointF(17.2, 6.8), 1.1, 1.1)
    elif kind == "tiktok":
        L(13.5, 4.5, 13.5, 15.5)
        path = QPainterPath(); path.moveTo(13.5, 4.5); path.cubicTo(13.9, 7.2, 15.7, 8.6, 19, 8.8)
        p.drawPath(path); p.drawEllipse(QPointF(10.6, 16.6), 3.1, 3.1)
    elif kind == "soundcloud":
        L(4.5, 13, 4.5, 16.5); L(7, 11, 7, 17); L(9.5, 9, 9.5, 17)
        p.drawRoundedRect(QRectF(11.5, 9.5, 9, 7.5), 3.6, 3.6)
    elif kind == "x":
        L(5, 4.5, 19, 19.5); L(19, 4.5, 5, 19.5)
    elif kind == "facebook":
        path = QPainterPath(); path.moveTo(14.5, 20.5); path.lineTo(14.5, 10.5); path.cubicTo(14.5, 7.4, 16, 5.8, 19, 6)
        p.drawPath(path); L(11, 12.5, 18, 12.5)
    elif kind == "other":
        p.drawRoundedRect(QRectF(5.5, 3.5, 13, 17), 2.5, 2.5); L(9, 12, 15, 12)


def paint_logo(p, s):
    p.setRenderHint(QPainter.Antialiasing)
    c1, c2 = QColor(P["a1"]), QColor(P["a2"])
    g = QLinearGradient(0, 0, s, s)
    g.setColorAt(0, c1); g.setColorAt(1, c2)
    p.setPen(Qt.NoPen); p.setBrush(g)
    p.drawRoundedRect(QRectF(0, 0, s, s), s * 0.3, s * 0.3)
    p.save()
    p.translate(s / 2, s / 2)
    w = QColor(255, 255, 255, 250)
    p.setPen(QPen(w, s * 0.075, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
    p.drawLine(QPointF(0, -s * 0.24), QPointF(0, s * 0.08))
    p.drawLine(QPointF(-s * 0.15, -s * 0.07), QPointF(0, s * 0.08))
    p.drawLine(QPointF(s * 0.15, -s * 0.07), QPointF(0, s * 0.08))
    p.drawLine(QPointF(-s * 0.22, s * 0.24), QPointF(s * 0.22, s * 0.24))
    p.restore()


def logo_icon():
    pm = QPixmap(128, 128)
    pm.fill(Qt.transparent)
    p = QPainter(pm)
    paint_logo(p, 128)
    p.end()
    return QIcon(pm)


# ================================================================ widgets
class IconButton(QAbstractButton):
    def __init__(self, kind, size=32, danger=False, tip=""):
        super().__init__()
        self.kind, self.danger, self.hover, self.spin, self.tint = kind, danger, False, 0.0, None
        self.setFixedSize(size, size)
        self.setCursor(Qt.PointingHandCursor)
        if tip:
            self.setToolTip(tip)

    def set_kind(self, k):
        self.kind = k
        self.update()

    def enterEvent(self, e):
        self.hover = True
        self.update()

    def leaveEvent(self, e):
        self.hover = False
        self.update()

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        w = self.width()
        if self.hover:
            p.setPen(Qt.NoPen)
            p.setBrush(QColor(P["bad"] if self.danger else P["surface2"]))
            p.drawRoundedRect(QRectF(0, 0, w, w), w * 0.3, w * 0.3)
        if self.hover and self.danger:
            col = QColor("#FFFFFF")
        elif self.tint:
            col = QColor(self.tint)
        else:
            col = QColor(P["text"] if self.hover else P["muted"])
        p.translate(w / 2, w / 2)
        p.scale(w / 32.0 * 1.12, w / 32.0 * 1.12)
        p.translate(-12, -12)
        if self.kind == "refresh" and self.spin:
            p.translate(12, 12); p.rotate(self.spin); p.translate(-12, -12)
        draw_icon(p, self.kind, col)


class SocialButton(QAbstractButton):
    GH = ("M8 0C3.58 0 0 3.58 0 8c0 3.54 2.29 6.53 5.47 7.59.4.07.55-.17.55-.38 0-.19-.01-.82-.01-1.49"
          "-2.01.37-2.53-.49-2.69-.94-.09-.23-.48-.94-.82-1.13-.28-.15-.68-.52-.01-.53.63-.01 1.08.58 1.23.82"
          ".72 1.21 1.87.87 2.33.66.07-.52.28-.87.51-1.07-1.78-.2-3.64-.89-3.64-3.95 0-.87.31-1.59.82-2.15"
          "-.08-.2-.36-1.02.08-2.12 0 0 .67-.21 2.2.82.64-.18 1.32-.27 2-.27.68 0 1.36.09 2 .27 1.53-1.04 2.2-.82"
          " 2.2-.82.44 1.1.16 1.92.08 2.12.51.56.82 1.27.82 2.15 0 3.07-1.87 3.75-3.65 3.95.29.25.54.73.54 1.48"
          " 0 1.07-.01 1.93-.01 2.2 0 .21.15.46.55.38A8.013 8.013 0 0016 8c0-4.42-3.58-8-8-8z")

    def __init__(self, kind, url):
        super().__init__()
        self.kind, self.hover = kind, False
        self.setFixedSize(28, 28)
        self.setCursor(Qt.PointingHandCursor)
        self.setToolTip({"github": "GitHub", "telegram": "Telegram", "instagram": "Instagram"}[kind])
        self.clicked.connect(lambda: QDesktopServices.openUrl(QUrl(url)))

    def enterEvent(self, e):
        self.hover = True
        self.update()

    def leaveEvent(self, e):
        self.hover = False
        self.update()

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        col = QColor(P["a1"] if self.hover else P["muted"])
        sz = 17.0
        p.translate((self.width() - sz) / 2, (self.height() - sz) / 2)
        if self.kind == "github":
            if QSvgRenderer is not None:
                svg = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 16 16"><path fill="%s" d="%s"/></svg>' % (col.name(), self.GH)
                QSvgRenderer(QByteArray(svg.encode())).render(p, QRectF(0, 0, sz, sz))
            return
        p.scale(sz / 24.0, sz / 24.0)
        if self.kind == "telegram":
            p.setPen(Qt.NoPen); p.setBrush(col); p.drawEllipse(QPointF(12, 12), 11.5, 11.5)
            p.setBrush(QColor(P["bg"]))
            p.drawPolygon(QPolygonF([QPointF(5.3, 11.9), QPointF(17.9, 6.9), QPointF(15.8, 17.2),
                                     QPointF(11.8, 14.2), QPointF(9.8, 16.4), QPointF(9.5, 13.0)]))
            p.setPen(QPen(col, 0.9, Qt.SolidLine, Qt.RoundCap)); p.drawLine(QPointF(9.5, 13.0), QPointF(15.4, 8.8))
        else:
            p.setPen(QPen(col, 2.0, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin)); p.setBrush(Qt.NoBrush)
            p.drawRoundedRect(QRectF(2.5, 2.5, 19, 19), 5.5, 5.5); p.drawEllipse(QPointF(12, 12), 4.4, 4.4)
            p.setPen(Qt.NoPen); p.setBrush(col); p.drawEllipse(QPointF(17.4, 6.6), 1.3, 1.3)


class Logo(QWidget):
    def __init__(self, size=30):
        super().__init__()
        self.setFixedSize(size, size)

    def paintEvent(self, _):
        p = QPainter(self)
        paint_logo(p, self.width())


class Toggle(QAbstractButton):
    def __init__(self, checked=False):
        super().__init__()
        self.setCheckable(True)
        self.setChecked(checked)
        self.setFixedSize(40, 22)
        self.setCursor(Qt.PointingHandCursor)

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        on = self.isChecked()
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(P["a1"] if on else P["line"]))
        p.drawRoundedRect(QRectF(0, 0, 40, 22), 11, 11)
        right = on != (self.layoutDirection() == Qt.RightToLeft)
        p.setBrush(QColor("#FFFFFF"))
        p.drawEllipse(QRectF(20 if right else 2, 2, 18, 18))


class Swatch(QAbstractButton):
    def __init__(self, name, selected):
        super().__init__()
        self.name, self.sel = name, selected
        self.setFixedSize(30, 30)
        self.setCursor(Qt.PointingHandCursor)

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        a1, a2 = ACCENTS[self.name]
        g = QLinearGradient(0, 0, 30, 30)
        g.setColorAt(0, QColor(a1)); g.setColorAt(1, QColor(a2))
        p.setPen(Qt.NoPen); p.setBrush(g)
        p.drawEllipse(QRectF(5, 5, 20, 20))
        if self.sel:
            p.setPen(QPen(QColor(P["text"]), 2)); p.setBrush(Qt.NoBrush)
            p.drawEllipse(QRectF(1.5, 1.5, 27, 27))


class Segmented(QFrame):
    changed = Signal(int)

    def __init__(self, labels, index=0):
        super().__init__()
        self.setObjectName("segbox")
        lay = QHBoxLayout(self)
        lay.setContentsMargins(3, 3, 3, 3)
        lay.setSpacing(2)
        self.group = QButtonGroup(self)
        self.group.setExclusive(True)
        self.btns = []
        for i, t in enumerate(labels):
            b = QPushButton(t)
            b.setObjectName("seg")
            b.setCheckable(True)
            b.setCursor(Qt.PointingHandCursor)
            self.group.addButton(b, i)
            lay.addWidget(b)
            self.btns.append(b)
        self.btns[index].setChecked(True)
        self.group.idClicked.connect(self.changed.emit)

    def set_labels(self, labels):
        for b, t in zip(self.btns, labels):
            b.setText(t)

    def index(self):
        return self.group.checkedId()

    def set_index(self, i):
        self.btns[i].setChecked(True)


class Stepper(QFrame):
    changed = Signal(int)

    def __init__(self, lo, hi, val, step=1, width=118, fmt=None):
        super().__init__()
        self.setObjectName("stepper")
        self.lo, self.hi, self.step, self.val, self.fmt = lo, hi, step, val, fmt
        lay = QHBoxLayout(self)
        lay.setContentsMargins(4, 3, 4, 3)
        lay.setSpacing(0)
        self.minus = IconButton("min", 26)
        self.plus = IconButton("plus", 26)
        self.lab = QLabel()
        self.lab.setAlignment(Qt.AlignCenter)
        self.lab.setLayoutDirection(Qt.LeftToRight)
        self.lab.setObjectName("stepval")
        lay.addWidget(self.minus); lay.addWidget(self.lab, 1); lay.addWidget(self.plus)
        self.setFixedWidth(width)
        self.minus.clicked.connect(lambda: self.bump(-1))
        self.plus.clicked.connect(lambda: self.bump(1))
        self._show()

    def _show(self):
        self.lab.setText(self.fmt(self.val) if self.fmt else num(self.val))

    def bump(self, d):
        self.set_value(self.val + d * self.step, emit=True)

    def set_value(self, v, emit=False):
        v = max(self.lo, min(self.hi, v))
        if v != self.val or not emit:
            self.val = v
            self._show()
            if emit:
                self.changed.emit(v)

    def wheelEvent(self, e):
        self.bump(1 if e.angleDelta().y() > 0 else -1)


class Combo(QComboBox):
    def paintEvent(self, e):
        super().paintEvent(e)
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        x = 16 if self.layoutDirection() == Qt.RightToLeft else self.width() - 16
        p.setPen(QPen(QColor(P["muted"]), 1.8, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
        y = self.height() / 2
        p.drawLine(QPointF(x - 4, y - 2), QPointF(x, y + 2)); p.drawLine(QPointF(x, y + 2), QPointF(x + 4, y - 2))


class ProgressBar(QWidget):
    def __init__(self):
        super().__init__()
        self.target, self.shown, self.color, self.indet = 0.0, 0.0, None, False
        self.setFixedHeight(6)
        self.timer = QTimer(self)          # indeterminate marquee
        self.timer.setInterval(50)
        self.timer.timeout.connect(self.update)
        self.ease = QTimer(self)           # smooth value changes
        self.ease.setInterval(30)
        self.ease.timeout.connect(self._ease)

    def set(self, value, color=None, indet=False):
        self.target, self.color = max(0.0, min(1.0, value)), color
        if indet != self.indet:
            self.indet = indet
            self.timer.start() if indet else self.timer.stop()
        if abs(self.target - self.shown) > 0.0015 and not self.ease.isActive():
            self.ease.start()
        self.update()

    def _ease(self):
        d = self.target - self.shown
        if abs(d) < 0.0015:
            self.shown = self.target
            self.ease.stop()
        else:
            self.shown += d * 0.22
        self.update()

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        w, h = self.width(), self.height()
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(P["line"] if P["mode"] == "dark" else P["surface2"]))
        p.drawRoundedRect(QRectF(0, 0, w, h), h / 2, h / 2)
        rtl = self.layoutDirection() == Qt.RightToLeft
        if self.indet:
            seg = w * 0.3
            x = ((time.time() * 0.9) % 1.0) * (w + seg) - seg
            x0, x1 = max(0, x), min(w, x + seg)
            if x1 > x0:
                p.setBrush(QColor(P["a1"]))
                r = QRectF(w - x1, 0, x1 - x0, h) if rtl else QRectF(x0, 0, x1 - x0, h)
                p.drawRoundedRect(r, h / 2, h / 2)
            return
        fw = w * self.shown
        if fw < 1:
            return
        if self.color:
            p.setBrush(QColor(self.color))
        else:
            g = QLinearGradient(0, 0, w, 0)
            g.setColorAt(0, QColor(P["a1"])); g.setColorAt(1, QColor(P["a2"]))
            p.setBrush(g)
        p.drawRoundedRect(QRectF(w - fw, 0, fw, h) if rtl else QRectF(0, 0, fw, h), h / 2, h / 2)


class Spinner(QWidget):
    def __init__(self, size=22):
        super().__init__()
        self.setFixedSize(size, size)
        self.angle = 0
        self.timer = QTimer(self)
        self.timer.setInterval(30)
        self.timer.timeout.connect(self._t)

    def _t(self):
        self.angle = (self.angle + 14) % 360
        self.update()

    def showEvent(self, e):
        self.timer.start()

    def hideEvent(self, e):
        self.timer.stop()

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        w = self.width()
        r = QRectF(3, 3, w - 6, w - 6)
        p.setPen(QPen(QColor(P["line"]), 2.5)); p.drawEllipse(r)
        p.setPen(QPen(QColor(P["a1"]), 2.5, Qt.SolidLine, Qt.RoundCap)); p.drawArc(r, int(-self.angle * 16), 100 * 16)


class ElidedLabel(QLabel):
    def paintEvent(self, _):
        p = QPainter(self)
        p.setFont(self.font())
        p.setPen(self.palette().color(self.foregroundRole()))
        txt = QFontMetrics(self.font()).elidedText(self.text(), Qt.ElideMiddle, max(10, self.width()))
        p.drawText(self.rect(), self.alignment(), txt)

    def minimumSizeHint(self):
        return QSize(20, super().minimumSizeHint().height())


class ClickLabel(QLabel):
    clicked = Signal()

    def __init__(self, *a):
        super().__init__(*a)
        self.setCursor(Qt.PointingHandCursor)

    def mousePressEvent(self, e):
        if e.button() == Qt.LeftButton:
            self.clicked.emit()


class FileTile(QWidget):
    def __init__(self, size=44):
        super().__init__()
        self.cat = "other"
        self.setFixedSize(size, size)

    def set_cat(self, cat):
        if cat != self.cat:
            self.cat = cat
            self.update()

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        w = self.width()
        col = QColor(CAT_COLORS.get(self.cat, CAT_COLORS["other"]))
        t = QColor(col)
        t.setAlpha(40)
        p.setPen(Qt.NoPen); p.setBrush(t)
        p.drawRoundedRect(QRectF(0, 0, w, w), 13, 13)
        p.translate(w / 2, w / 2)
        s = w * 0.5 / 24.0
        p.scale(s, s)
        p.translate(-12, -12)
        draw_icon(p, self.cat, col)


class Root(QFrame):
    """Window background: soft drifting colour blobs and falling sakura petals.
    Pre-rendered pixmaps + ~12 fps, paused when hidden or not focused, can be turned off."""

    def __init__(self):
        super().__init__()
        self.setObjectName("root")
        self._key, self._tile, self._blobs, self._petal = None, None, [], None
        self.anim, self.paused, self.t0 = True, False, time.time()
        rnd = random.Random(7)
        self.petals = [dict(x=rnd.random(), ph=rnd.random(), sp=0.02 + rnd.random() * 0.03,
                            sz=0.75 + rnd.random() * 0.9, sw=0.5 + rnd.random() * 1.1,
                            rot=18 + rnd.random() * 60, al=0.4 + rnd.random() * 0.5) for _ in range(13)]
        self.timer = QTimer(self)
        self.timer.setInterval(80)
        self.timer.timeout.connect(self._tick)

    def set_animated(self, on):
        self.anim = on
        if on and self.isVisible():
            self.timer.start()
        elif not on:
            self.timer.stop()
        self.update()

    def set_paused(self, v):
        self.paused = v

    def showEvent(self, e):
        if self.anim:
            self.timer.start()

    def hideEvent(self, e):
        self.timer.stop()

    def _tick(self):
        if not self.paused:
            self.update()

    def _build(self):
        key = (P["mode"], P["a1"], P["a2"])
        if key == self._key:
            return
        self._key = key
        light = P["mode"] == "light"
        pm = QPixmap(24, 24)
        pm.fill(Qt.transparent)
        q = QPainter(pm)
        q.setRenderHint(QPainter.Antialiasing)
        q.setPen(Qt.NoPen)
        q.setBrush(QColor(0, 0, 0, 18) if light else QColor(255, 255, 255, 14))
        q.drawEllipse(QPointF(12, 12), 1.0, 1.0)
        q.end()
        self._tile = pm

        def blob(color, strength):
            b = QPixmap(512, 512)
            b.fill(Qt.transparent)
            qq = QPainter(b)
            qq.setRenderHint(QPainter.Antialiasing)
            g = QRadialGradient(256, 256, 256)
            c = QColor(color)
            c.setAlphaF(strength); g.setColorAt(0, c)
            c.setAlphaF(strength * 0.35); g.setColorAt(0.55, c)
            c.setAlphaF(0.0); g.setColorAt(1, c)
            qq.setPen(Qt.NoPen); qq.setBrush(g); qq.drawEllipse(0, 0, 512, 512)
            qq.end()
            return b

        s = 0.60 if light else 0.30
        third = "#8FD3FF" if light else mix(P["a1"], P["a2"], 0.5).name()
        self._blobs = [blob(P["a1"], s), blob(P["a2"], s * 0.9), blob(third, s * 0.8)]

        pt = QPixmap(40, 40)
        pt.fill(Qt.transparent)
        q = QPainter(pt)
        q.setRenderHint(QPainter.Antialiasing)
        path = QPainterPath()
        path.moveTo(20, 37)
        path.cubicTo(3, 29, 3, 10, 16, 3)
        path.lineTo(20, 9)
        path.lineTo(24, 3)
        path.cubicTo(37, 10, 37, 29, 20, 37)
        g = QLinearGradient(0, 0, 40, 40)
        g.setColorAt(0, QColor(P["a2"])); g.setColorAt(1, QColor(P["a1"]))
        q.setPen(Qt.NoPen); q.setBrush(g); q.drawPath(path)
        q.end()
        self._petal = pt

    def paintEvent(self, _):
        self._build()
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.setRenderHint(QPainter.SmoothPixmapTransform)
        w, h = self.width(), self.height()
        light = P["mode"] == "light"
        path = QPainterPath()
        path.addRoundedRect(QRectF(0.5, 0.5, w - 1, h - 1), 20, 20)
        p.setClipPath(path)
        p.fillPath(path, QColor(P["bg"]))
        if self.anim:
            t = time.time() - self.t0
            src = QRectF(0, 0, 512, 512)
            for i, b in enumerate(self._blobs):
                ph = i * 2.1
                size = (560 + 60 * math.sin(t * 0.17 + ph)) * (w / 1060.0 if w > 700 else 1)
                cx = w * (0.18 + 0.64 * ((i * 0.41) % 1.0)) + math.sin(t * 0.11 + ph) * w * 0.12
                cy = h * (0.22 + 0.56 * ((i * 0.57) % 1.0)) + math.cos(t * 0.09 + ph) * h * 0.12
                p.drawPixmap(QRectF(cx - size / 2, cy - size / 2, size, size), b, src)
            p.fillRect(self.rect(), QBrush(self._tile))
            base = 0.75 if light else 0.32
            for d in self.petals:
                y = ((t * d["sp"] + d["ph"]) % 1.0) * (h + 90) - 45
                x = d["x"] * w + math.sin(t * d["sw"] + d["ph"] * 6.28) * 28
                p.save()
                p.translate(x, y)
                p.rotate((t * d["rot"] + d["ph"] * 360) % 360)
                p.setOpacity(d["al"] * base)
                s = 24 * d["sz"]
                p.drawPixmap(QRectF(-s / 2, -s / 2, s, s), self._petal, QRectF(0, 0, 40, 40))
                p.restore()
            p.setOpacity(1.0)
        else:
            p.fillRect(self.rect(), QBrush(self._tile))
            g = QRadialGradient(w * (0.15 if not is_fa() else 0.85), 0, w * 0.6)
            c = QColor(P["a1"]); c.setAlpha(34 if not light else 40)
            g.setColorAt(0, c); c.setAlpha(0); g.setColorAt(1, c)
            p.fillRect(self.rect(), g)
        p.setClipping(False)
        p.setPen(QPen(QColor(P["line"]), 1)); p.setBrush(Qt.NoBrush)
        p.drawRoundedRect(QRectF(0.5, 0.5, w - 1, h - 1), 20, 20)


class NavButton(QAbstractButton):
    def __init__(self, icon, key):
        super().__init__()
        self.icon_kind, self.key, self.hover = icon, key, False
        self.setCheckable(True)
        self.setCursor(Qt.PointingHandCursor)
        self.setFixedHeight(42)
        self.text_cache = ""

    def enterEvent(self, e):
        self.hover = True
        self.update()

    def leaveEvent(self, e):
        self.hover = False
        self.update()

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.setRenderHint(QPainter.TextAntialiasing)
        on, w, h = self.isChecked(), self.width(), self.height()
        rtl = self.layoutDirection() == Qt.RightToLeft
        if on or self.hover:
            p.setPen(Qt.NoPen)
            if on:
                g = QLinearGradient(0, 0, w, 0)
                g.setColorAt(0, mix(P["surface"], P["a1"], 0.20)); g.setColorAt(1, mix(P["surface"], P["a2"], 0.08))
                p.setBrush(g)
            else:
                p.setBrush(QColor(P["surface2"]))
            p.drawRoundedRect(QRectF(0, 0, w, h), 12, 12)
        if on:
            p.setBrush(QColor(P["a1"])); p.setPen(Qt.NoPen)
            p.drawRoundedRect(QRectF(w - 4 if rtl else 0, 10, 4, h - 20), 2, 2)
        col = QColor(P["a1"]) if on else QColor(P["text"] if self.hover else P["muted"])
        ix = w - 16 - 22 if rtl else 16
        p.save()
        p.translate(ix, (h - 22) / 2)
        p.scale(22 / 24.0, 22 / 24.0)
        draw_icon(p, self.icon_kind, col)
        p.restore()
        p.setPen(QColor(P["text"]) if on else col)
        p.setFont(ui_font(13, on))
        tx = 16 + 22 + 15
        r = QRectF(0, 0, w - tx - 10, h)
        r.moveLeft(10 if rtl else tx)
        p.drawText(r, (Qt.AlignRight if rtl else Qt.AlignLeft) | Qt.AlignVCenter, self.text())


class Sheet(QDialog):
    """Frameless rounded dialog."""

    def __init__(self, parent, width):
        super().__init__(parent)
        self.setWindowFlags(Qt.Dialog | Qt.FramelessWindowHint)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setModal(True)
        self.setFixedWidth(width)
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        self.frame = QFrame()
        self.frame.setObjectName("sheet")
        outer.addWidget(self.frame)
        self.body = QVBoxLayout(self.frame)
        self.body.setContentsMargins(22, 20, 22, 20)
        self.body.setSpacing(10)

    def mousePressEvent(self, e):
        if e.button() == Qt.LeftButton and self.windowHandle():
            self.windowHandle().startSystemMove()

    def buttons(self, ok_key, on_ok, cancel=True):
        row = QHBoxLayout()
        row.addStretch()
        if cancel:
            c = QPushButton(tr("cancel"))
            c.setObjectName("ghost"); c.setCursor(Qt.PointingHandCursor); c.clicked.connect(self.reject)
            row.addWidget(c)
        o = QPushButton(tr(ok_key))
        o.setObjectName("primary"); o.setCursor(Qt.PointingHandCursor); o.clicked.connect(on_ok)
        row.addWidget(o)
        self.body.addSpacing(4)
        self.body.addLayout(row)
        return o


class SpeedChart(QWidget):
    """Live speed graph. hist = deque of bytes/s samples (one per 0.5 s)."""

    def __init__(self, hist_fn):
        super().__init__()
        self.hist_fn = hist_fn
        self.setMinimumHeight(170)
        self.timer = QTimer(self)
        self.timer.setInterval(500)
        self.timer.timeout.connect(self.update)
        self.timer.start()

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.setRenderHint(QPainter.TextAntialiasing)
        w, h = self.width(), self.height()
        data = list(self.hist_fn())[-120:]
        p.setPen(Qt.NoPen); p.setBrush(QColor(P["surface2"]))
        p.drawRoundedRect(QRectF(0, 0, w, h), 14, 14)
        if len(data) < 2:
            return
        top = max(max(data) * 1.15, 1024.0)
        pad = 14
        pw, ph = w - pad * 2, h - pad * 2 - 6
        rtl = self.layoutDirection() == Qt.RightToLeft
        pts = []
        for i, v in enumerate(data):
            x = pad + pw * (i / 119.0 if len(data) < 120 else i / (len(data) - 1.0))
            if len(data) < 120:
                x = pad + pw * ((i + 120 - len(data)) / 119.0)
            x = (w - x) if rtl else x
            pts.append(QPointF(x, pad + 3 + ph * (1 - v / top)))
        p.setPen(QPen(QColor(P["line"]), 1))
        for k in (0.25, 0.5, 0.75):
            y = pad + 3 + ph * k
            p.drawLine(QPointF(pad, y), QPointF(w - pad, y))
        area = QPainterPath()
        area.moveTo(pts[0].x(), h - pad - 3)
        for q in pts:
            area.lineTo(q)
        area.lineTo(pts[-1].x(), h - pad - 3)
        area.closeSubpath()
        g = QLinearGradient(0, 0, 0, h)
        c = QColor(P["a1"]); c.setAlpha(110); g.setColorAt(0, c); c.setAlpha(0); g.setColorAt(1, c)
        p.fillPath(area, g)
        line = QPainterPath()
        line.moveTo(pts[0])
        for q in pts[1:]:
            line.lineTo(q)
        p.setBrush(Qt.NoBrush)
        p.setPen(QPen(QColor(P["a1"]), 2.2, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
        p.drawPath(line)
        p.setPen(QColor(P["muted"])); p.setFont(ui_font(11))
        p.drawText(QRectF(pad, 4, w - pad * 2, 16), (Qt.AlignRight | Qt.AlignVCenter) if not rtl else (Qt.AlignLeft | Qt.AlignVCenter),
                   f"{tr('c_peak')}: {num(fmt_speed(max(data)))}")


class Toast(QFrame):
    action = Signal()

    def __init__(self, parent):
        super().__init__(parent)
        self.setObjectName("toast")
        lay = QHBoxLayout(self)
        lay.setContentsMargins(16, 10, 10, 10)
        lay.setSpacing(12)
        self.lab = QLabel()
        self.btn = QPushButton()
        self.btn.setObjectName("primary")
        self.btn.setCursor(Qt.PointingHandCursor)
        self.btn.clicked.connect(self._act)
        lay.addWidget(self.lab)
        lay.addWidget(self.btn)
        self.timer = QTimer(self)
        self.timer.setSingleShot(True)
        self.timer.timeout.connect(self.hide)
        self.hide()

    def _act(self):
        self.hide()
        self.action.emit()

    def show_msg(self, text, btn=None, ms=4000):
        self.lab.setText(text)
        self.btn.setVisible(bool(btn))
        if btn:
            self.btn.setText(btn)
        self.adjustSize()
        p = self.parentWidget()
        self.move((p.width() - self.width()) // 2, p.height() - self.height() - 46)
        self.show()
        self.raise_()
        self.timer.start(ms if not btn else 9000)


def fade_in(w, ms=220):
    """Short opacity fade for a widget; the effect is removed afterwards so painting stays cheap."""
    eff = QGraphicsOpacityEffect(w)
    w.setGraphicsEffect(eff)
    a = QPropertyAnimation(eff, b"opacity", w)
    a.setDuration(ms)
    a.setStartValue(0.0)
    a.setEndValue(1.0)
    a.setEasingCurve(QEasingCurve.OutCubic)
    a.finished.connect(lambda: w.setGraphicsEffect(None))
    a.start()
    w._fade = a


class Gauge(QWidget):
    """Semi-circular speed gauge (value in Mbps). Animated, timer runs only while moving."""
    clicked = Signal()

    def __init__(self):
        super().__init__()
        self.setMinimumSize(300, 196)
        self.target, self.val, self.mx, self.unit, self.sub = 0.0, 0.0, 10.0, "Mbps", ""
        self.setCursor(Qt.PointingHandCursor)
        self.timer = QTimer(self)
        self.timer.setInterval(30)
        self.timer.timeout.connect(self._tick)

    def set_value(self, v, sub=""):
        self.target, self.sub = max(0.0, v), sub
        if not self.timer.isActive():
            self.timer.start()
        self.update()

    def _nice(self):
        top = max(self.target, self.val) * 1.08
        return next((m for m in (10, 25, 50, 100, 250, 500, 1000, 2000) if m >= top), 4000)

    def _tick(self):
        d, dm = self.target - self.val, self._nice() - self.mx
        self.val += d * 0.16
        self.mx += dm * 0.12
        if abs(d) < 0.02 and abs(dm) < 0.2:
            self.val, self.mx = self.target, float(self._nice())
            self.timer.stop()
        self.update()

    def mousePressEvent(self, e):
        if e.button() == Qt.LeftButton:
            self.clicked.emit()

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.setRenderHint(QPainter.TextAntialiasing)
        w, h = self.width(), self.height()
        R = min(w / 2 - 30, h * 0.62)
        c = QPointF(w / 2, h * 0.60)
        rect = QRectF(c.x() - R, c.y() - R, 2 * R, 2 * R)
        p.setBrush(Qt.NoBrush)
        p.setPen(QPen(QColor(P["line"] if P["mode"] == "dark" else P["surface2"]), 14, Qt.SolidLine, Qt.RoundCap))
        p.drawArc(rect, 210 * 16, -240 * 16)
        frac = max(0.0, min(1.0, self.val / self.mx))
        if frac > 0.002:
            glow = QColor(P["a1"]); glow.setAlpha(50)
            p.setPen(QPen(glow, 22, Qt.SolidLine, Qt.RoundCap))
            p.drawArc(rect, 210 * 16, int(-240 * frac * 16))
            p.setPen(QPen(mix(P["a1"], P["a2"], frac), 14, Qt.SolidLine, Qt.RoundCap))
            p.drawArc(rect, 210 * 16, int(-240 * frac * 16))
        p.setFont(ui_font(10))
        p.setPen(QColor(P["muted"]))
        for i in range(6):
            a = math.radians(210 - 240 * i / 5.0)
            r = R - 24
            tx, ty = c.x() + r * math.cos(a), c.y() - r * math.sin(a)
            p.drawText(QRectF(tx - 20, ty - 8, 40, 16), Qt.AlignCenter, num(int(round(self.mx * i / 5.0))))
        p.setPen(QColor(P["text"]))
        p.setFont(ui_font(40, True))
        txt = f"{self.val:.1f}" if self.val < 100 else f"{self.val:.0f}"
        p.drawText(QRectF(c.x() - 100, c.y() - 40, 200, 54), Qt.AlignCenter, num(txt))
        p.setFont(ui_font(13, True))
        p.setPen(QColor(P["a1"]))
        p.drawText(QRectF(c.x() - 80, c.y() + 14, 160, 20), Qt.AlignCenter, self.unit)
        p.setFont(ui_font(11))
        p.setPen(QColor(P["muted"]))
        p.drawText(QRectF(c.x() - 90, c.y() + 34, 180, 18), Qt.AlignCenter, self.sub)


def build_qss():
    a1, a2 = P["a1"], P["a2"]
    fam = ", ".join(f'"{f}"' for f in stack())
    return f"""
    * {{ font-family: {fam}; font-size: 13px; color: {P['text']}; }}
    QLabel {{ background: transparent; }}
    QToolTip {{ background: {P['surface2']}; color: {P['text']}; border: 1px solid {P['line']}; padding: 5px 8px; border-radius: 6px; }}
    QMenu {{ background: {P['surface']}; border: 1px solid {P['line']}; border-radius: 10px; padding: 6px; }}
    QMenu::item {{ padding: 7px 24px; border-radius: 7px; }}
    QMenu::item:selected {{ background: {P['surface2']}; }}
    QMenu::separator {{ height: 1px; background: {P['line']}; margin: 5px 8px; }}
    #sheet {{ background: {P['surface']}; border: 1px solid {P['line']}; border-radius: 18px; }}
    #side {{ background: transparent; }}
    #card {{ background: {P['surface']}; border: 1px solid {P['line']}; border-radius: 16px; }}
    #row {{ background: {P['surface']}; border: 1px solid {P['line']}; border-radius: 16px; }}
    #row:hover {{ border: 1px solid {mix(P['line'], P['a1'], 0.5).name()}; }}
    #inner {{ background: {P['surface2']}; border-radius: 12px; }}
    #segbox {{ background: {P['surface2']}; border-radius: 12px; }}
    #stepper {{ background: {P['surface2']}; border-radius: 12px; }}
    #warn {{ background: {P['surface2']}; border: 1px solid {P['warn']}; border-radius: 12px; }}
    #toast {{ background: {P['surface']}; border: 1px solid {a1}; border-radius: 16px; }}
    #brand {{ font-size: 15px; font-weight: 700; }}
    #h1 {{ font-size: 21px; font-weight: 700; }}
    #h2 {{ font-size: 14px; font-weight: 700; }}
    #muted {{ color: {P['muted']}; font-size: 12px; }}
    #small {{ color: {P['muted']}; font-size: 11px; }}
    #name {{ font-size: 13px; font-weight: 700; }}
    #stepval {{ font-size: 13px; font-weight: 700; }}
    #err {{ color: {P['bad']}; font-size: 12px; }}
    #chip {{ border-radius: 8px; padding: 1px 9px; font-size: 11px; font-weight: 700; background: {P['surface2']}; }}
    QPushButton {{ border: none; border-radius: 12px; padding: 9px 18px; font-weight: 700; }}
    QPushButton#primary {{ background: qlineargradient(x1:0,y1:0,x2:1,y2:0, stop:0 {a1}, stop:1 {a2}); color: {ON_ACCENT}; }}
    QPushButton#primary:hover {{ background: {a1}; }}
    QPushButton#primary:disabled {{ background: {P['line']}; color: {P['muted']}; }}
    QPushButton#ghost {{ background: {P['surface2']}; }}
    QPushButton#ghost:hover {{ background: {P['line']}; }}
    QPushButton#pill {{ background: {P['surface2']}; border-radius: 11px; padding: 4px 13px; font-size: 12px; }}
    QPushButton#pill:hover {{ background: {P['line']}; }}
    QPushButton#seg {{ background: transparent; border-radius: 9px; padding: 6px 14px; color: {P['muted']}; font-size: 12px; }}
    QPushButton#seg:hover {{ color: {P['text']}; }}
    QPushButton#seg:checked {{ background: qlineargradient(x1:0,y1:0,x2:1,y2:0, stop:0 {a1}, stop:1 {a2}); color: {ON_ACCENT}; }}
    QLineEdit, QComboBox, QPlainTextEdit {{ background: {P['surface2']}; border: 1px solid transparent; border-radius: 11px; padding: 9px 12px; selection-background-color: {a1}; selection-color: {ON_ACCENT}; }}
    QLineEdit:focus, QComboBox:focus, QPlainTextEdit:focus {{ border: 1px solid {a1}; }}
    QComboBox::drop-down {{ border: none; width: 26px; }}
    QComboBox QAbstractItemView {{ background: {P['surface2']}; border: 1px solid {P['line']}; selection-background-color: {a1}; selection-color: {ON_ACCENT}; outline: none; padding: 4px; }}
    QScrollArea {{ background: transparent; border: none; }}
    QScrollArea > QWidget > QWidget {{ background: transparent; }}
    QScrollBar:vertical {{ background: transparent; width: 7px; margin: 2px; }}
    QScrollBar::handle:vertical {{ background: {P['line']}; border-radius: 3px; min-height: 28px; }}
    QScrollBar::handle:vertical:hover {{ background: {a1}; }}
    QScrollBar::add-line, QScrollBar::sub-line {{ height: 0; }}
    """
