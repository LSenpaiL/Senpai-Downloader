<div align="center">

# 🌸 Senpai Downloader

**A fast, modern, multi-connection download manager for Windows — with a YouTube downloader, speed test, queue manager and a beautiful Persian/English UI.**

Built with Python & PySide6 · Every icon hand-drawn with QPainter · No external UI assets

[![Python](https://img.shields.io/badge/Python-3.9%2B-blue?logo=python&logoColor=white)](https://www.python.org/)
[![PySide6](https://img.shields.io/badge/PySide6-Qt%20for%20Python-41CD52?logo=qt&logoColor=white)](https://pypi.org/project/PySide6/)
[![yt-dlp](https://img.shields.io/badge/yt--dlp-powered-FF0000?logo=youtube&logoColor=white)](https://github.com/yt-dlp/yt-dlp)
[![Platform](https://img.shields.io/badge/Platform-Windows-0078D6?logo=windows&logoColor=white)](#)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](#-license)

[English](#-english) · [فارسی](#-فارسی)

</div>

---

## 📸 Screenshots

<div align="center">

| Downloads | Queue manager |
|:---------:|:-------------:|
| ![Downloads](images/1.png) | ![Queue](images/2.png) |

| Speed test | YouTube downloader |
|:----------:|:------------------:|
| ![Speed test](images/3.png) | ![YouTube](images/4.png) |

</div>

---

## 🇬🇧 English

**Senpai Downloader** is a sleek, dark-themed download manager for Windows that combines everything you need for grabbing files off the internet into one polished app. It's not just a downloader — it's a full-featured toolbox built with **Python** and **PySide6**, with a custom UI, smooth animations, and full **English + Persian (فارسی)** support.

### ✨ Features

- ⚡ **Multi-connection downloads** — up to 64 parallel connections per file for maximum speed
- 📥 **Smart queue manager** — control simultaneous downloads, reorder the queue, pause/resume, schedule a start time, and even auto-shutdown your PC when everything's done
- 🎬 **Built-in YouTube downloader** — grab video (up to 4K) or extract audio (MP3, M4A, FLAC, Opus, WAV…) with quality and bitrate selection, plus full playlist support
- 🚀 **Speed test** — measure your real download speed with auto-selected or custom servers, with a live gauge and speed graph
- 📂 **Auto-categorization** — finished files get sorted into folders by type (video, audio, archive, document, image…)
- 🔗 **Drag & drop + clipboard detection** — just drop links or copy them and the app offers to download
- 🌐 **Proxy support** — for restricted networks
- 🎨 **4 accent colors**, **light & dark themes**, animated background, and a system-tray mode so it keeps running in the background
- 🌍 **Full RTL Persian UI** — switch languages instantly

### 🛠 Tech Stack

| Component | Used for |
|-----------|----------|
| **Python 3** + **PySide6** (Qt for Python) | Application framework & UI |
| **yt-dlp** | YouTube extraction |
| **requests** | Download engine |
| **FFmpeg** *(optional)* | Merging HD video & converting audio |
| **QPainter** | Every icon, progress bar, toggle and chart is hand-drawn — no external UI assets |

### 📦 Installation

#### Option 1 — Windows Installer (recommended)
Grab the ready-made installer from the [**Releases**](../../releases) page. **No Python required.**

#### Option 2 — Run from source
```bash
pip install PySide6 requests yt-dlp
python senpai_downloader.py
```

> ⚠️ `engine.py`, `kit.py` and the `fonts/` folder must sit next to the main file.

### 🚀 Quick Start

1. Open the app — it starts in the **Downloads** page
2. Click **New download**, paste your links (one per line), pick a folder and hit **Add**
3. Or simply **drag & drop** links into the window, or **copy** a link and let the app detect it
4. For YouTube: go to the **YouTube** tab, paste a link, choose video/audio quality, and download
5. Use the **Queue manager** to control simultaneous downloads, speed limits and scheduling
6. Use the **Speed test** tab to measure your real connection speed

### 🧩 Project Structure

```
SenpaiDownloader/
├── senpai_downloader.py   # Main app — windows, pages, dialogs
├── kit.py                 # UI kit — theme, fonts, strings, icons, widgets
├── engine.py              # Download engine, queue manager, speed test
├── fonts/                 # Bundled fonts (fa/ and en/)
├── images/                # Screenshots used in the README
└── config.json            # Created on first run (settings)
```

### ❓ FAQ

**Do I need FFmpeg?**
Only for merging HD video (1080p+) and converting audio formats. The YouTube page will guide you if it's missing.

**Does it work on macOS / Linux?**
It's built and tested for Windows. The UI may run elsewhere, but tray, startup and shutdown features are Windows-specific.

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

- ⚡ **دانلود چنداتصاله** — تا ۶۴ اتصال همزمان برای هر فایل، برای بیشترین سرعت
- 📥 **مدیریت هوشمند صف** — کنترل دانلودهای همزمان، تغییر ترتیب صف، توقف/ادامه، زمان‌بندی شروع، و حتی خاموش شدن خودکار سیستم پس از اتمام
- 🎬 **دانلودر یوتیوب داخلی** — دانلود ویدیو (تا 4K) یا استخراج صدا (MP3، M4A، FLAC، Opus، WAV…) با انتخاب کیفیت و بیت‌ریت، به‌همراه پشتیبانی کامل از پلی‌لیست
- 🚀 **تست سرعت** — اندازه‌گیری سرعت واقعی دانلود با سرور خودکار یا دلخواه، همراه با گیج زنده و نمودار سرعت
- 📂 **دسته‌بندی خودکار** — فایل‌های تمام‌شده بر اساس نوع در پوشه‌های جدا مرتب می‌شوند (ویدیو، صدا، فشرده، سند، تصویر…)
- 🔗 **Drag & Drop و تشخیص کلیپ‌بورد** — لینک‌ها را رها کنید یا کپی کنید و برنامه پیشنهاد دانلود می‌دهد
- 🌐 **پشتیبانی از پروکسی** — برای شبکه‌های محدود
- 🎨 **۴ رنگ تم**، **تم روشن و تاریک**، پس‌زمینه‌ی متحرک، و حالت tray تا برنامه در پس‌زمینه بماند
- 🌍 **رابط فارسی کامل (RTL)** — تغییر زبان فوری

### 🛠 تکنولوژی‌ها

| بخش | کاربرد |
|-----|--------|
| **Python 3** + **PySide6** | فریم‌ورک و رابط کاربری |
| **yt-dlp** | استخراج از یوتیوب |
| **requests** | موتور دانلود |
| **FFmpeg** *(اختیاری)* | ترکیب ویدیوی HD و تبدیل فرمت صدا |
| **QPainter** | تمام آیکون‌ها، نوار پیشرفت، سوییچ‌ها و نمودارها دست‌ساز هستند — بدون فایل گرافیکی خارجی |

### 📦 نصب

#### روش اول — اینستالر ویندوز (پیشنهادی)
از صفحه‌ی [**Releases**](../../releases) اینستالر آماده را دانلود کنید. **نیازی به پایتون نیست.**

#### روش دوم — اجرا از سورس
```bash
pip install PySide6 requests yt-dlp
python senpai_downloader.py
```

> ⚠️ فایل‌های `engine.py`، `kit.py` و پوشه‌ی `fonts/` باید کنار فایل اصلی باشند.

### 🚀 شروع سریع

1. برنامه را باز کنید — در صفحه‌ی **دانلودها** شروع می‌شود
2. روی **دانلود جدید** بزنید، لینک‌ها را (هر خط یکی) بچسبانید، پوشه را انتخاب و **افزودن** را بزنید
3. یا فقط لینک‌ها را داخل پنجره **رها کنید**، یا یک لینک را **کپی** کنید تا برنامه تشخیص دهد
4. برای یوتیوب: به تب **یوتیوب** بروید، لینک را بچسبانید، کیفیت ویدیو/صدا را انتخاب و دانلود کنید
5. از **مدیریت صف** برای کنترل دانلودهای همزمان، محدودیت سرعت و زمان‌بندی استفاده کنید
6. از تب **تست سرعت** برای اندازه‌گیری سرعت واقعی اتصال خود استفاده کنید

### 🧩 ساختار پروژه

```
SenpaiDownloader/
├── senpai_downloader.py   # برنامه‌ی اصلی — پنجره‌ها، صفحات، دیالوگ‌ها
├── kit.py                 # کیت رابط کاربری — تم، فونت، رشته‌ها، آیکون‌ها، ویجت‌ها
├── engine.py              # موتور دانلود، مدیریت صف، تست سرعت
├── fonts/                 # فونت‌های همراه (fa/ و en/)
├── images/                # اسکرین‌شات‌های استفاده‌شده در README
└── config.json            # در اولین اجرا ساخته می‌شود (تنظیمات)
```

### ❓ سوالات متداول

**آیا به FFmpeg نیاز دارم؟**
فقط برای ترکیب ویدیوی HD (۱۰۸۰p به بالا) و تبدیل فرمت صدا. اگر نصب نباشد، صفحه‌ی یوتیوب راهنمایی‌تان می‌کند.

**روی macOS یا لینوکس کار می‌کند؟**
برای ویندوز ساخته و تست شده. رابط کاربری ممکن است جای دیگر اجرا شود، اما tray، اجرا همراه ویندوز و خاموشی خودکار مخصوص ویندوز هستند.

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
