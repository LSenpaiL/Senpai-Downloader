<div align="center">

# 🌸 Senpai Downloader

**A fast, modern, multi-connection download manager for Windows — with a multi-network accelerator, video & music downloader, speed test, queue manager and a beautiful Persian/English UI.**

Built with Python & PySide6 · Every icon hand-drawn with QPainter · No external UI assets

[![Python](https://img.shields.io/badge/Python-3.9%2B-blue?logo=python&logoColor=white)](https://www.python.org/)
[![PySide6](https://img.shields.io/badge/PySide6-Qt%20for%20Python-41CD52?logo=qt&logoColor=white)](https://pypi.org/project/PySide6/)
[![yt-dlp](https://img.shields.io/badge/yt--dlp-powered-FF0000?logo=youtube&logoColor=white)](https://github.com/yt-dlp/yt-dlp)
[![Platform](https://img.shields.io/badge/Platform-Windows%2010%20%2F%2011%20(64--bit)-0078D6?logo=windows&logoColor=white)](#)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](#-license)

[English](#-english) · [فارسی](#-فارسی)

</div>

---

## 📸 Screenshots

<div align="center">

| Downloads | Queue manager |
|:---------:|:-------------:|
| ![Downloads](images/1.png) | ![Queue](images/2.png) |

| Speed test | Video & Music |
|:----------:|:-------------:|
| ![Speed test](images/3.png) | ![Video & Music](images/4.png) |

</div>

---

## 🇬🇧 English

**Senpai Downloader** is a sleek, dark-themed download manager for Windows that combines everything you need for grabbing files off the internet into one polished app. It's not just a downloader — it's a full-featured toolbox built with **Python** and **PySide6**, with a custom UI, smooth animations, and full **English + Persian (فارسی)** support.

### ✨ Features

- ⚡ **Multi-connection downloads** — up to 64 parallel connections per file, plus a new **multi-network accelerator** that combines several connections at once (see below)
- 🌐 **Multi-network downloader (NEW)** — bond multiple network connections together (Wi-Fi + Ethernet, USB tethering, phone hotspots…) and download over all of them at the same time. If one link drops, the others keep going automatically
- 📥 **Smart queue manager** — control simultaneous downloads, reorder the queue, pause/resume, schedule a start time, and even auto-shutdown your PC when everything's done
- 🎬 **Video & music downloader** — grab video (up to 4K) or extract audio (MP3, M4A, FLAC, Opus, WAV…) from **YouTube, Instagram, TikTok, SoundCloud** and 1800+ other sites, with quality and bitrate selection and full playlist support
- 🚀 **Speed test** — measure your real download speed with auto-selected or custom servers, with a live gauge and speed graph
- 📂 **Auto-categorization** — finished files get sorted into folders by type (video, audio, archive, document, image…)
- 🔗 **Drag & drop + clipboard detection** — just drop links or copy them and the app offers to download
- 🌐 **Proxy support + browser-cookie login** — for restricted networks and sites that need a login (e.g. Instagram)
- 🎨 **4 accent colors**, **light & dark themes**, animated background, and a system-tray mode so it keeps running in the background
- 🌍 **Full RTL Persian UI** — switch languages instantly

### 🌐 Multi-network accelerator

Senpai Downloader can **combine several network connections and download over all of them simultaneously**:

- Each download spreads across every selected connection at the same time
- If one connection drops, the rest keep downloading automatically — no interruption
- Combine **Ethernet + Wi-Fi**, **USB tethering from a phone**, **mobile hotspots**, etc.
- One Wi-Fi adapter can join one network at a time — to combine several Wi-Fi networks, plug in a USB Wi-Fi adapter for each one
- Manage, enable/disable and test each connection right from the **Multi-connection** page

### 🛠 Tech Stack

| Component | Used for |
|-----------|----------|
| **Python 3** + **PySide6** (Qt for Python) | Application framework & UI |
| **yt-dlp** | Video & music extraction (YouTube, Instagram, TikTok, SoundCloud…) |
| **requests** | Download engine |
| **psutil** | Network connection discovery |
| **FFmpeg** *(optional)* | Merging HD video & converting audio |
| **QPainter** | Every icon, progress bar, toggle and chart is hand-drawn — no external UI assets |

### 📦 Installation

#### Option 1 — Windows Installer (recommended)
Grab the ready-made installer from the [**Releases**](../../releases) page. **No Python required.**

#### Option 2 — Run from source
```bash
pip install PySide6 requests yt-dlp psutil
python senpai_downloader.py
```

> ⚠️ `engine.py`, `kit.py`, `netlinks.py` and the `fonts/` folder must sit next to the main file.

### 🚀 Quick Start

1. Open the app — it starts in the **Downloads** page
2. Click **New download**, paste your links (one per line), pick a folder and hit **Add**
3. Or simply **drag & drop** links into the window, or **copy** a link and let the app detect it
4. For video/music: go to the **Video & Music** tab, paste a link, choose video/audio quality, and download
5. Open the **Multi-connection** page to combine your network connections for maximum speed
6. Use the **Queue manager** to control simultaneous downloads, speed limits and scheduling
7. Use the **Speed test** tab to measure your real connection speed

### 🧩 Project Structure

```
SenpaiDownloader/
├── senpai_downloader.py   # Main app — windows, pages, dialogs
├── kit.py                 # UI kit — theme, fonts, strings, icons, widgets
├── netlinks.py            # Network discovery + multi-connection binding
├── engine.py              # Download engine, queue manager, speed test
├── fonts/                 # Bundled fonts (fa/ and en/)
├── images/                # Screenshots used in the README
└── config.json            # Created on first run (settings)
```

### ❓ FAQ

**How does the multi-network downloader work?**
It binds each download's connections to different network cards, so traffic flows over all your connections at once. Go to the **Multi-connection** page, enable the links you want to combine, and turn on *Use all selected connections together*.

**Do I need FFmpeg?**
Only for merging HD video (1080p+) and converting audio formats. The Video & Music page will guide you if it's missing.

**Does it work on macOS / Linux?**
It's built and tested for **Windows 10 & 11 (64-bit)**. The UI may run elsewhere, but tray, startup, shutdown and the Wi-Fi multi-connection features are Windows-specific.

**Where are my settings saved?**
In `config.json` next to the app data folder.

### 👤 Author

Made with ❤️ by **LSenpaiL**

- GitHub: [github.com/LSenpaiL](https://github.com/LSenpaiL)
- Telegram: [t.me/LSenpaiL](https://t.me/LSenpaiL)
- Instagram: [instagram.com/LSenpaiL](https://instagram.com/LSenpaiL)

### 📄 License

Released under the **MIT License** — free to use, modify and share.

---

## 🇮🇷 فارسی

**سنپای دانلودر** یک دانلودمنیجر مدرن و خوش‌ساخت برای ویندوز است که هر چیزی که برای دانلود فایل از اینترنت لازم دارید را در یک برنامه‌ی یکپارچه جمع کرده. این فقط یک دانلودر نیست — یک جعبه‌ابزار کامل است که با **پایتون** و **PySide6** ساخته شده، با رابط کاربری سفارشی، انیمیشن‌های نرم و پشتیبانی کامل از **انگلیسی و فارسی**.

### ✨ امکانات

- ⚡ **دانلود چنداتصاله** — تا ۶۴ اتصال همزمان برای هر فایل، به‌همراه **شتاب‌دهنده‌ی چندشبکه‌ای** جدید (پایین‌تر ببینید)
- 🌐 **دانلودر چندشبکه‌ای (جدید)** — چند اتصال شبکه را با هم ترکیب کنید (وای‌فای + کابل، USB tethering گوشی، هات‌اسپات…) و همزمان از همه‌ی آن‌ها دانلود کنید. اگر یکی قطع شود، بقیه خودکار ادامه می‌دهند
- 📥 **مدیریت هوشمند صف** — کنترل دانلودهای همزمان، تغییر ترتیب صف، توقف/ادامه، زمان‌بندی شروع، و حتی خاموش شدن خودکار سیستم پس از اتمام
- 🎬 **دانلودر ویدیو و موزیک** — دانلود ویدیو (تا 4K) یا استخراج صدا (MP3، M4A، FLAC، Opus، WAV…) از **یوتیوب، اینستاگرام، تیک‌تاک، ساندکلود** و بیش از ۱۸۰۰ سایت دیگر، با انتخاب کیفیت و بیت‌ریت و پشتیبانی کامل از پلی‌لیست
- 🚀 **تست سرعت** — اندازه‌گیری سرعت واقعی دانلود با سرور خودکار یا دلخواه، همراه با گیج زنده و نمودار سرعت
- 📂 **دسته‌بندی خودکار** — فایل‌های تمام‌شده بر اساس نوع در پوشه‌های جدا مرتب می‌شوند (ویدیو، صدا، فشرده، سند، تصویر…)
- 🔗 **Drag & Drop و تشخیص کلیپ‌بورد** — لینک‌ها را رها کنید یا کپی کنید و برنامه پیشنهاد دانلود می‌دهد
- 🌐 **پشتیبانی از پروکسی + ورود با کوکی مرورگر** — برای شبکه‌های محدود و سایت‌هایی که نیاز به ورود دارند (مثل اینستاگرام)
- 🎨 **۴ رنگ تم**، **تم روشن و تاریک**، پس‌زمینه‌ی متحرک، و حالت tray تا برنامه در پس‌زمینه بماند
- 🌍 **رابط فارسی کامل (RTL)** — تغییر زبان فوری

### 🌐 شتاب‌دهنده‌ی چندشبکه‌ای

سنپای دانلودر می‌تواند **چند اتصال شبکه را با هم ترکیب کند و همزمان از همه‌ی آن‌ها دانلود کند**:

- هر دانلود به‌طور همزمان روی همه‌ی اتصال‌های انتخاب‌شده پخش می‌شود
- اگر یک اتصال قطع شود، بقیه خودکار ادامه می‌دهند — بدون وقفه
- ترکیب **کابل + وای‌فای**، **USB tethering گوشی**، **هات‌اسپات موبایل** و…
- هر کارت وای‌فای فقط به یک شبکه وصل می‌شود؛ برای ترکیب چند وای‌فای، برای هر شبکه یک کارت وای‌فای USB جدا وصل کنید
- مدیریت، فعال/غیرفعال کردن و تست هر اتصال مستقیماً از صفحه‌ی **اتصال چندگانه**

### 🛠 تکنولوژی‌ها

| بخش | کاربرد |
|-----|--------|
| **Python 3** + **PySide6** | فریم‌ورک و رابط کاربری |
| **yt-dlp** | استخراج ویدیو و موزیک (یوتیوب، اینستاگرام، تیک‌تاک، ساندکلود…) |
| **requests** | موتور دانلود |
| **psutil** | شناسایی اتصال‌های شبکه |
| **FFmpeg** *(اختیاری)* | ترکیب ویدیوی HD و تبدیل فرمت صدا |
| **QPainter** | تمام آیکون‌ها، نوار پیشرفت، سوییچ‌ها و نمودارها دست‌ساز هستند — بدون فایل گرافیکی خارجی |

### 📦 نصب

#### روش اول — اینستالر ویندوز (پیشنهادی)
از صفحه‌ی [**Releases**](../../releases) اینستالر آماده را دانلود کنید. **نیازی به پایتون نیست.**

#### روش دوم — اجرا از سورس
```bash
pip install PySide6 requests yt-dlp psutil
python senpai_downloader.py
```

> ⚠️ فایل‌های `engine.py`، `kit.py`، `netlinks.py` و پوشه‌ی `fonts/` باید کنار فایل اصلی باشند.

### 🚀 شروع سریع

1. برنامه را باز کنید — در صفحه‌ی **دانلودها** شروع می‌شود
2. روی **دانلود جدید** بزنید، لینک‌ها را (هر خط یکی) بچسبانید، پوشه را انتخاب و **افزودن** را بزنید
3. یا فقط لینک‌ها را داخل پنجره **رها کنید**، یا یک لینک را **کپی** کنید تا برنامه تشخیص دهد
4. برای ویدیو/موزیک: به تب **ویدیو و موزیک** بروید، لینک را بچسبانید، کیفیت ویدیو/صدا را انتخاب و دانلود کنید
5. صفحه‌ی **اتصال چندگانه** را باز کنید تا اتصال‌های شبکه را برای بیشترین سرعت ترکیب کنید
6. از **مدیریت صف** برای کنترل دانلودهای همزمان، محدودیت سرعت و زمان‌بندی استفاده کنید
7. از تب **تست سرعت** برای اندازه‌گیری سرعت واقعی اتصال خود استفاده کنید

### 🧩 ساختار پروژه

```
SenpaiDownloader/
├── senpai_downloader.py   # برنامه‌ی اصلی — پنجره‌ها، صفحات، دیالوگ‌ها
├── kit.py                 # کیت رابط کاربری — تم، فونت، رشته‌ها، آیکون‌ها، ویجت‌ها
├── netlinks.py            # شناسایی شبکه + اتصال چندگانه
├── engine.py              # موتور دانلود، مدیریت صف، تست سرعت
├── fonts/                 # فونت‌های همراه (fa/ و en/)
├── images/                # اسکرین‌شات‌های استفاده‌شده در README
└── config.json            # در اولین اجرا ساخته می‌شود (تنظیمات)
```

### ❓ سوالات متداول

**دانلودر چندشبکه‌ای چطور کار می‌کند؟**
اتصال‌های هر دانلود را به کارت‌های شبکه‌ی مختلف می‌بندد، پس ترافیک همزمان از همه‌ی اتصال‌ها عبور می‌کند. به صفحه‌ی **اتصال چندگانه** بروید، اتصال‌هایی که می‌خواهید ترکیب شوند را فعال کنید و گزینه‌ی *استفاده‌ی همزمان از همه‌ی اتصال‌های انتخاب‌شده* را روشن کنید.

**آیا به FFmpeg نیاز دارم؟**
فقط برای ترکیب ویدیوی HD (۱۰۸۰p به بالا) و تبدیل فرمت صدا. اگر نصب نباشد، صفحه‌ی ویدیو و موزیک راهنمایی‌تان می‌کند.

**روی macOS یا لینوکس کار می‌کند؟**
برای **ویندوز ۱۰ و ۱۱ (۶۴ بیت)** ساخته و تست شده. رابط کاربری ممکن است جای دیگر اجرا شود، اما tray، اجرا همراه ویندوز، خاموشی خودکار و قابلیت چندشبکه‌ای وای‌فای مخصوص ویندوز هستند.

**تنظیمات کجا ذخیره می‌شوند؟**
در فایل `config.json` کنار پوشه‌ی داده‌های برنامه.

### 👤 سازنده

ساخته‌شده با ❤️ توسط **LSenpaiL**

- گیت‌هاب: [github.com/LSenpaiL](https://github.com/LSenpaiL)
- تلگرام: [t.me/LSenpaiL](https://t.me/LSenpaiL)
- اینستاگرام: [instagram.com/LSenpaiL](https://instagram.com/LSenpaiL)

### 📄 لایسنس

تحت **لایسنس MIT** منتشر شده — آزاد برای استفاده، تغییر و اشتراک‌گذاری.

---

<div align="center">

**🌸 اگر از این پروژه خوشتان آمد، یک ⭐ ستاره بدهید! 🌸**

Made with ❤️ by [LSenpaiL](https://github.com/LSenpaiL)

</div>
