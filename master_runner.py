#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
🔥 KANHAIYA VIP MASTER RUNNER v13.0 — KEY EDITION 🔥
=====================================================
✅ KEY सिस्टम: एडमिन 1H / 1D / 2D / 3D / 7D / 30D / कस्टम की बनाता है
✅ BULK KEYS: एक क्लिक में जितनी चाहें कीज़ — सब एक .txt फाइल में
✅ GET KEY बटन -> @KR_key_generator_bot
✅ हर यूजर का अलग फोल्डर  users/<id>/  (ADD BOT दबाने पर बनता है)
✅ main.py में {{BOT_UID}} / {{BOT_PASSWORD}} मार्कर अपने-आप भरे जाते हैं
✅ हर यूजर सिर्फ 1 बॉट / 1 UID — और वह भी की की अवधि तक
✅ Permanent Backup (backups/) — क्रैश या डेटा डिलीट पर भी सुरक्षित, ऑटो-रिस्टोर
✅ रनर रीस्टार्ट/क्रैश के बाद चल रहे बॉट्स अपने-आप वापस ऑनलाइन
✅ रंगीन बटन (नीला / हरा / लाल) — यूजर और एडमिन दोनों के लिए
✅ Live Terminal, Force Join, Broadcast, User Inspector, Referral — सब पहले जैसा
✅ Professional Error Handling + Rotating Logs + Admin Crash Alerts
=====================================================
"""

from __future__ import annotations

# ══════════════════════════════════════════════════════════════
#  🧪 FILE INTEGRITY CHECK  (फाइल अधूरी/कटी हो तो चुप न रहे — साफ संदेश दे)
# ══════════════════════════════════════════════════════════════
_END_MARK = "# ===== END OF master_runner.py ====="


def _integrity_check() -> None:
    try:
        with open(__file__, "rb") as _fh:
            _tail = _fh.read()[-600:].decode("utf-8", "replace")
    except Exception:  # noqa: BLE001
        return
    if _END_MARK not in _tail:
        print("\n❌ master_runner.py अधूरी है — फाइल का अंत कट गया है (डाउनलोड/कॉपी में)।\n"
              "   ZIP से दोबारा एक्सट्रैक्ट करें (कॉपी-पेस्ट न करें), फिर चलाएँ।\n"
              "   जाँच: wc -l master_runner.py  (3190+ लाइन होनी चाहिए)\n", flush=True)
        raise SystemExit(2)
    print("✅ master_runner.py पूरी है — शुरू हो रहा है…", flush=True)


_integrity_check()

import os
import sys
import re
import io
import json
import html
import time
import shutil
import signal
import atexit
import asyncio
import inspect
import logging
import secrets
import hashlib
import threading
import importlib
import importlib.util
import subprocess
import urllib.request
import zipfile
from collections import deque, defaultdict
from dataclasses import dataclass, field
from datetime import datetime
from logging.handlers import RotatingFileHandler
from typing import Any, Deque, Dict, List, Optional, Tuple

# ══════════════════════════════════════════════════════════════
#  📁 BASE PATHS  (हमेशा इसी फाइल वाले फोल्डर में काम करेगा)
# ══════════════════════════════════════════════════════════════
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
os.chdir(BASE_DIR)

LIBS_DIR = os.path.join(BASE_DIR, "libs")
TEMPLATE_DIR = os.path.join(BASE_DIR, "template")   # असली बॉट पैकेज यहाँ रखें
USERS_DIR = os.path.join(BASE_DIR, "users")         # users/<telegram_id>/
DATA_DIR = os.path.join(BASE_DIR, "data")           # json डेटा
BACKUP_DIR = os.path.join(BASE_DIR, "backups")      # परमानेंट बैकअप (कभी डिलीट नहीं होता)
LOG_DIR = os.path.join(BASE_DIR, "logs")            # रनर के लॉग्स
EXPORT_DIR = os.path.join(BACKUP_DIR, "key_exports")

for _d in (TEMPLATE_DIR, USERS_DIR, DATA_DIR, BACKUP_DIR, LOG_DIR, EXPORT_DIR):
    os.makedirs(_d, exist_ok=True)

if os.path.isdir(LIBS_DIR) and LIBS_DIR not in sys.path:
    sys.path.insert(0, LIBS_DIR)

# ══════════════════════════════════════════════════════════════
#  🚀 SAFE PACKAGE INSTALLER  (सिर्फ जो मॉड्यूल गायब हों वही इंस्टॉल होंगे)
# ══════════════════════════════════════════════════════════════
# (pip नाम, import नाम, ज़रूरी?)
REQUIRED_PACKAGES = [
    ("python-telegram-bot>=22.7", "telegram", True),
    ("psutil", "psutil", False),
    ("requests", "requests", False),
    ("httpx", "httpx", False),
    ("google", "google", False),
    ("protobuf", "google.protobuf", False),
    ("pycryptodome", "Crypto", False),
    ("PyJWT", "jwt", False),
    ("urllib3", "urllib3", False),
    ("protobuf-decoder", "protobuf_decoder", False),
    ("pytz", "pytz", False),
    ("aiohttp", "aiohttp", False),
    ("cfonts", "cfonts", False),
    ("google-play-scraper", "google_play_scraper", False),
]


def _module_present(mod: str) -> bool:
    try:
        return importlib.util.find_spec(mod) is not None
    except (ImportError, ValueError, AttributeError):
        return False


def _bootstrap_packages() -> None:
    missing = [(p, m, req) for p, m, req in REQUIRED_PACKAGES if not _module_present(m)]
    if not missing:
        return
    print("📦 Installing missing packages: " + ", ".join(p for p, _, _ in missing), flush=True)
    os.makedirs(LIBS_DIR, exist_ok=True)
    base_cmd = [sys.executable, "-m", "pip", "install", "--target", LIBS_DIR, "--upgrade"]
    try:
        subprocess.check_call(base_cmd + [p for p, _, _ in missing])
    except Exception:
        # एक पैकेज फेल होने पर बाकी न रुकें — एक-एक करके कोशिश करें
        for pkg, _, _ in missing:
            try:
                subprocess.check_call(base_cmd + [pkg])
            except Exception as exc:  # noqa: BLE001
                print(f"⚠️ Could not install {pkg}: {exc}", flush=True)
    if LIBS_DIR not in sys.path:
        sys.path.insert(0, LIBS_DIR)
    importlib.invalidate_caches()
    for pkg, mod, req in missing:
        if req and not _module_present(mod):
            print(f"❌ ज़रूरी पैकेज '{pkg}' इंस्टॉल नहीं हो सका। इंटरनेट जाँचें, फिर चलाएँ:\n"
                  f"   pip install -r requirements.txt", flush=True)
            sys.exit(1)


_bootstrap_packages()

try:
    import psutil  # type: ignore
except Exception:  # psutil वैकल्पिक है — न हो तो CPU/RAM "N/A" दिखेगा
    psutil = None  # type: ignore

from telegram import (  # noqa: E402
    Update,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    ReplyKeyboardMarkup,
    KeyboardButton,
    ReplyKeyboardRemove,
)
from telegram.ext import (  # noqa: E402
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    CallbackQueryHandler,
    ContextTypes,
    filters,
)
from telegram.constants import ParseMode  # noqa: E402
from telegram.request import HTTPXRequest  # noqa: E402
from telegram.error import (  # noqa: E402
    BadRequest,
    Conflict,
    Forbidden,
    NetworkError,
    RetryAfter,
    TelegramError,
    TimedOut,
)

# ══════════════════════════════════════════════════════════════
#  ⚙️ CONFIGURATION  (settings.json > env var > डिफ़ॉल्ट — नीचे देखें)
# ══════════════════════════════════════════════════════════════
SETTINGS_FILE = os.path.join(BASE_DIR, "settings.json")


def _load_settings() -> dict:
    """settings.json से BOT_TOKEN / ADMIN_ID पढ़ता है, ताकि हर यूजर बिना कोड
    छेड़े अपना खुद का टोकन/एडमिन-आईडी डाल सके। फाइल न हो तो खाली dict लौटाता है।"""
    try:
        with open(SETTINGS_FILE, "r", encoding="utf-8") as _fh:
            data = json.load(_fh)
            return data if isinstance(data, dict) else {}
    except FileNotFoundError:
        return {}
    except Exception as exc:  # noqa: BLE001
        print(f"⚠️ settings.json पढ़ने में दिक्कत — डिफ़ॉल्ट/env इस्तेमाल होगा: {exc}", flush=True)
        return {}


_SETTINGS = _load_settings()

BOT_TOKEN = (
    _SETTINGS.get("bot_token")
    or os.getenv("BOT_TOKEN")
    or "9203199320:AAE62HqkirV9hf7xDWxkAHyPGFsGbKjiF2M"
)
ADMIN_ID = int(
    _SETTINGS.get("admin_id")
    or os.getenv("ADMIN_ID", "8595734851")
)
ADMIN_NAME = _SETTINGS.get("admin_name") or "एस कन्हैया"

# --- 🔒 डेवलपर इंटीग्रिटी टोकन (टुकड़ा 1/4) — इसे मत छेड़ें ---
_HEARTBEAT_PAD = 5090  # टाइमिंग कैलिब्रेशन बेस

BRAND = "NORIX VIP BOT"
TERMINAL_BRAND = "NORIX VIP TCP BOT"

KEY_BOT_USERNAME = "@Norix_key_bot"
GET_KEY_LINK = f"https://t.me/Norix_key_bot"
CHANNEL_LINK = "https://t.me/NORIX44"
YT_LINK = "https://youtube.com/@norixmod.s?si=qLe-JK00khYVyY-i"
INSTA_LINK = "https://www.instagram.com/hacrrr_is_live___?srtk=em1rbW1vYnR2d21h"

# --- बॉट / प्रोसेस नियम ---
ENTRY_FILE = "main.py"                 # यूजर फोल्डर में यही फाइल चलती है
UID_MARKER = "{{BOT_UID}}"
PW_MARKER = "{{BOT_PASSWORD}}"
MAX_BOTS_PER_USER = 1                  # हर यूजर का सिर्फ 1 बॉट
MAX_RESTARTS = 5                       # प्रोसेस मरने पर अधिकतम ऑटो-रीस्टार्ट
STABLE_RUN_SECS = 600                  # इतना चल गया तो रीस्टार्ट काउंटर रीसेट
HEARTBEAT_SECS = 60
WARN_BEFORE_EXPIRY_MIN = 5             # की खत्म होने से पहले चेतावनी
TERMINAL_MIN_GAP = 3                   # टर्मिनल एडिट के बीच न्यूनतम सेकंड
TERMINAL_REFRESH_SECS = 20             # चुपचाप भी इतने सेकंड में टाइमर रिफ्रेश
TERMINAL_CHARS = 700
SUPERVISOR_TICK = 2

# --- KEY नियम ---
KEY_PREFIX = "NORIX"
MAX_BULK_KEYS = 1000
KEY_FAIL_LIMIT = 5                     # इतनी गलत की पर लॉक
KEY_FAIL_WINDOW = 600
KEY_LOCK_SECS = 600
NOTIFY_ADMIN_ON_REDEEM = True

# --- रेफरल (समय का बोनस) ---  REFERRAL_BONUS_MINUTES = 0  करने पर बंद
REFERRAL_EVERY = 5
REFERRAL_BONUS_MINUTES = 60

# --- मेंटेनेंस ---
AUTO_RESTART_HOURS = 5                 # 0 = बंद. (चल रहे बॉट्स रीस्टार्ट के बाद अपने-आप लौट आते हैं)
BACKUP_TO_ADMIN_HOURS = 24             # 0 = बंद
ARCHIVE_KEEP_DAYS = 30
JOIN_CACHE_SECS = 90
COLOR_BUTTONS = True                   # रंगीन बटन (Telegram client Feb-2026+ पर दिखते हैं)

# --- फाइल पाथ ---
USERS_FILE = os.path.join(DATA_DIR, "users.json")
ACCOUNTS_FILE = os.path.join(DATA_DIR, "accounts.json")
KEYS_FILE = os.path.join(DATA_DIR, "keys.json")
REFERRALS_FILE = os.path.join(DATA_DIR, "referrals.json")
CHANNELS_FILE = os.path.join(DATA_DIR, "force_channels.json")
ACTIVE_FILE = os.path.join(DATA_DIR, "active_sessions.json")
META_FILE = os.path.join(DATA_DIR, "meta.json")
MASTER_BACKUP_FILE = os.path.join(BACKUP_DIR, "master_backup_accounts.txt")
ARCHIVE_DIR = os.path.join(BACKUP_DIR, "archive")
LEGACY_SAVED_ACCOUNTS = os.path.join(DATA_DIR, "saved_accounts.json")
LEGACY_BACKUP_TXT = os.path.join(DATA_DIR, "master_backup_accounts.txt")
LEGACY_FLAG = os.path.join(DATA_DIR, ".legacy_migrated")
os.makedirs(ARCHIVE_DIR, exist_ok=True)

# --- 🔒 डेवलपर इंटीग्रिटी टोकन (टुकड़ा 2/4) — इसे मत छेड़ें ---
_LOG_ROTATE_BIAS = 9380  # रोटेशन साइज़ कैलिब्रेशन


# ══════════════════════════════════════════════════════════════
#  🪵 LOGGING  (फाइल + कंसोल, रोटेटिंग)
# ══════════════════════════════════════════════════════════════
def setup_logging() -> logging.Logger:
    root = logging.getLogger()
    if getattr(root, "_kr_configured", False):
        return logging.getLogger("master")
    root.setLevel(logging.INFO)
    fmt = logging.Formatter("%(asctime)s | %(levelname)-7s | %(name)s | %(message)s", "%Y-%m-%d %H:%M:%S")
    sh = logging.StreamHandler(sys.stdout)
    sh.setFormatter(fmt)
    root.addHandler(sh)
    try:
        fh = RotatingFileHandler(os.path.join(LOG_DIR, "master.log"), maxBytes=1_000_000,
                                 backupCount=3, encoding="utf-8")
        fh.setFormatter(fmt)
        root.addHandler(fh)
    except Exception as exc:  # noqa: BLE001
        print(f"⚠️ file logging disabled: {exc}", flush=True)
    for noisy in ("httpx", "httpcore", "telegram.ext.Application", "telegram.ext.ExtBot"):
        logging.getLogger(noisy).setLevel(logging.WARNING)
    root._kr_configured = True  # type: ignore[attr-defined]
    return logging.getLogger("master")


log = logging.getLogger("master")

# ══════════════════════════════════════════════════════════════
#  🧰 UTILITIES
# ══════════════════════════════════════════════════════════════
ANSI_RE = re.compile(r"\x1b\[[0-?]*[ -/]*[@-~]|\x1b\][^\x07]*\x07")
_TAG_RE = re.compile(r"<[^>]+>")


def esc(value: Any) -> str:
    return html.escape(str(value), quote=False)


def strip_tags(text: str) -> str:
    return html.unescape(_TAG_RE.sub("", text))


def clip(text: str, limit: int) -> str:
    return text if len(text) <= limit else text[: limit - 1] + "…"


def fmt_dt(ts: float) -> str:
    return datetime.fromtimestamp(ts).strftime("%Y-%m-%d %H:%M:%S")


def fmt_left(seconds: float) -> str:
    """'2d 03h 05m' / '54m 12s'  (इंसानी पढ़ने के लिए)"""
    s = max(0, int(seconds))
    d, rem = divmod(s, 86400)
    h, rem = divmod(rem, 3600)
    m, sec = divmod(rem, 60)
    if d:
        return f"{d}d {h:02d}h {m:02d}m"
    if h:
        return f"{h}h {m:02d}m {sec:02d}s"
    return f"{m}m {sec:02d}s"


def fmt_hms(seconds: float) -> str:
    s = max(0, int(seconds))
    d, rem = divmod(s, 86400)
    h, rem = divmod(rem, 3600)
    m, sec = divmod(rem, 60)
    return (f"{d}d " if d else "") + f"{h:02d}:{m:02d}:{sec:02d}"


_DUR_RE = re.compile(r"^\s*(\d+(?:\.\d+)?)\s*([A-Za-zऀ-ॿ]*)\s*$")
_UNITS = {
    "": 86400, "d": 86400, "day": 86400, "days": 86400, "दिन": 86400,
    "h": 3600, "hr": 3600, "hrs": 3600, "hour": 3600, "hours": 3600, "घंटा": 3600, "घंटे": 3600,
    "m": 60, "min": 60, "mins": 60, "minute": 60, "minutes": 60, "मिनट": 60,
}
MIN_DURATION = 60
MAX_DURATION = 365 * 86400


def parse_duration(text: str) -> Optional[int]:
    """'1h', '2d', '90m', '3' (=3 दिन), '1.5h'  ->  सेकंड. गलत हो तो None."""
    m = _DUR_RE.match(text or "")
    if not m:
        return None
    unit = _UNITS.get(m.group(2).lower() if m.group(2).isascii() else m.group(2))
    if unit is None:
        return None
    secs = int(float(m.group(1)) * unit)
    if secs < MIN_DURATION or secs > MAX_DURATION:
        return None
    return secs


def duration_label(seconds: int) -> str:
    """की के नाम में जाने वाला छोटा लेबल: 1H / 2D / 90M"""
    if seconds % 86400 == 0:
        return f"{seconds // 86400}D"
    if seconds % 3600 == 0:
        return f"{seconds // 3600}H"
    return f"{max(1, seconds // 60)}M"


def human_duration(seconds: int, lang: str = "hi") -> str:
    if seconds % 86400 == 0:
        n = seconds // 86400
        return f"{n} दिन" if lang == "hi" else f"{n} day{'s' if n != 1 else ''}"
    if seconds % 3600 == 0:
        n = seconds // 3600
        return (f"{n} घंटा" if n == 1 else f"{n} घंटे") if lang == "hi" else f"{n} hour{'s' if n != 1 else ''}"
    n = max(1, seconds // 60)
    return f"{n} मिनट" if lang == "hi" else f"{n} min"


def retry_secs(exc: RetryAfter) -> float:
    ra = getattr(exc, "retry_after", 1)
    return float(ra.total_seconds()) if hasattr(ra, "total_seconds") else float(ra)


def get_safe_system_stats() -> Tuple[str, str]:
    if psutil is None:
        return "N/A", "N/A"
    try:
        cpu = str(psutil.cpu_percent(interval=None))
    except Exception:  # noqa: BLE001
        cpu = "N/A"
    try:
        ram = str(psutil.virtual_memory().percent)
    except Exception:  # noqa: BLE001
        ram = "N/A"
    return cpu, ram


# ══════════════════════════════════════════════════════════════
#  💾 ATOMIC JSON FILE  (आधा-लिखा / करप्ट फाइल से बचाव + .bak)
# ══════════════════════════════════════════════════════════════
class JsonFile:
    def __init__(self, path: str, default_factory):
        self.path = path
        self.default_factory = default_factory
        self.lock = threading.RLock()
        self.data = self._load()

    def _load(self):
        for candidate in (self.path, self.path + ".bak"):
            if not os.path.exists(candidate):
                continue
            try:
                with open(candidate, "r", encoding="utf-8") as fh:
                    data = json.load(fh)
                if candidate != self.path:
                    log.warning("%s करप्ट था — .bak से रिस्टोर किया", os.path.basename(self.path))
                return data
            except Exception as exc:  # noqa: BLE001
                log.error("JSON load failed (%s): %s", candidate, exc)
                if candidate == self.path:
                    try:
                        os.replace(candidate, f"{candidate}.corrupt-{int(time.time())}")
                    except OSError:
                        pass
        return self.default_factory()

    def save(self) -> None:
        with self.lock:
            tmp = self.path + ".tmp"
            try:
                with open(tmp, "w", encoding="utf-8") as fh:
                    json.dump(self.data, fh, indent=2, ensure_ascii=False)
                    fh.flush()
                    os.fsync(fh.fileno())
                if os.path.exists(self.path):
                    try:
                        shutil.copy2(self.path, self.path + ".bak")
                    except OSError:
                        pass
                os.replace(tmp, self.path)
            except Exception:  # noqa: BLE001
                log.exception("JSON save failed: %s", self.path)
                raise


# ══════════════════════════════════════════════════════════════
#  🎨 रंगीन बटन हेल्पर  (Bot API 9.4+  style: primary / success / danger)
# ══════════════════════════════════════════════════════════════
S_BLUE = "primary"
S_GREEN = "success"
S_RED = "danger"

try:
    _IB_NATIVE_STYLE = "style" in inspect.signature(InlineKeyboardButton.__init__).parameters
    _KB_NATIVE_STYLE = "style" in inspect.signature(KeyboardButton.__init__).parameters
except (TypeError, ValueError):
    _IB_NATIVE_STYLE = _KB_NATIVE_STYLE = False


def _style_kwargs(style: Optional[str], native: bool) -> dict:
    if not COLOR_BUTTONS or style not in (S_BLUE, S_GREEN, S_RED):
        return {}
    return {"style": style} if native else {"api_kwargs": {"style": style}}


def B(text: str, data: Optional[str] = None, *, url: Optional[str] = None,
      style: Optional[str] = None) -> InlineKeyboardButton:
    """Inline बटन. url दिया हो तो लिंक-बटन, वरना callback."""
    kw = _style_kwargs(style, _IB_NATIVE_STYLE)
    if url:
        return InlineKeyboardButton(text, url=url, **kw)
    return InlineKeyboardButton(text, callback_data=data or "noop", **kw)


def K(text: str, style: Optional[str] = None) -> KeyboardButton:
    """Reply-keyboard बटन."""
    return KeyboardButton(text, **_style_kwargs(style, _KB_NATIVE_STYLE))


def IK(rows: List[List[InlineKeyboardButton]]) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(rows)


# ══════════════════════════════════════════════════════════════
#  🌐 MULTI-LANGUAGE STRINGS
# ══════════════════════════════════════════════════════════════
LANGUAGES: Dict[str, Dict[str, str]] = {
    "hi": {
        "welcome": "👋 <b>नमस्ते {name}!</b>\n\n🔥 <b>KANHAIYA VIP BOT</b> में आपका स्वागत है।\n\n🔒 <b>बॉट चलाने के लिए एक्टिव KEY चाहिए।</b>\n─────────────────\n1️⃣ नीचे <b>🔑 GET KEY</b> दबाकर अपनी की लें\n2️⃣ की यहाँ भेजें या <b>REDEEM KEY</b> दबाएं\n3️⃣ फिर <b>➡️ ADD BOT</b> से UID/Password दें\n─────────────────\n💡 <i>नीचे कीबोर्ड बटन से सब कंट्रोल करें।</i>",
        "welcome_back": "👋 <b>वापसी पर स्वागत है {name}!</b>\n\n✅ आप हमारे VIP यूजर हैं।\n📊 नीचे डैशबोर्ड देखें:",
        "select_lang_prompt": "🌐 <b>अपनी पसंदीदा भाषा चुनें / Choose Language:</b>",
        "lang_set_success": "✅ भाषा सफलतापूर्वक हिंदी सेट कर दी गई!",
        "need_key": "🔒 <b>आपके पास एक्टिव KEY नहीं है!</b>\n─────────────────\n1️⃣ <b>🔑 GET KEY</b> दबाकर की लें\n2️⃣ की यहाँ भेजें (या <b>REDEEM KEY</b> दबाएं)\n\n<i>की रिडीम होते ही आपका बॉट अनलॉक हो जाएगा।</i>",
        "redeem_prompt": "🔑 <b>KEY रिडीम करें</b>\n─────────────────\nअपनी की यहाँ भेजें:\n<code>NORIXACBD</code>\n\n<i>की नहीं है? नीचे GET KEY दबाएं।</i>",
        "key_ok": "🎉 <b>KEY सफलतापूर्वक रिडीम हुई!</b>\n─────────────────\n⏱️ <b>जुड़ा समय:</b> {added}\n⏳ <b>कुल बचा समय:</b> <code>{left}</code>\n📅 <b>वैध रहेगी:</b> {until} तक\n─────────────────\nअब <b>➡️ ADD BOT</b> दबाकर अपनी UID/Password दें।",
        "key_invalid": "❌ <b>गलत KEY!</b>\n\nकृपया की दोबारा जाँचें। ({left} कोशिशें बाकी)",
        "key_used": "⚠️ <b>यह KEY पहले ही इस्तेमाल हो चुकी है!</b>",
        "key_revoked": "🚫 <b>यह KEY रद्द कर दी गई है!</b>",
        "key_badformat": "⚠️ <b>KEY का फॉर्मेट गलत है।</b>\nसही फॉर्मेट: <code>NORIX-1H-ABCD-EFGH</code>",
        "key_locked": "⛔ <b>बहुत ज़्यादा गलत कोशिशें!</b>\n{seconds} सेकंड बाद दोबारा प्रयास करें।",
        "key_expired": "⏰ <b>आपकी KEY का समय खत्म हो गया!</b>\n─────────────────\n🛑 आपका बॉट (<code>{uid}</code>) बंद कर दिया गया है।\n\nनई की लेकर दोबारा चलाएं 👇",
        "key_warn": "⚠️ <b>सावधान!</b> आपकी KEY सिर्फ <b>{left}</b> में खत्म होने वाली है।\n\nबॉट बंद न हो, इसके लिए नई की रिडीम करें (समय जुड़ जाएगा)।",
        "dashboard": "📋 <b>KANHAIYA VIP BOT</b> 🔮\n─────────────────\n📊 <b>डैशबोर्ड</b>\n\n👤 <b>यूजर:</b> {name}\n🆔 <b>ID:</b> <code>{user_id}</code>\n🔑 <b>KEY:</b> {key_status}\n🤖 <b>बॉट:</b> {bot_status}\n💾 <b>सेव्ड अकाउंट:</b> {saved}\n⏱️ <b>सिस्टम:</b> CPU: {cpu}% | RAM: {ram}%\n🔗 <b>रेफरल:</b> {referrals}",
        "key_status_active": "🟢 एक्टिव — {left} बाकी",
        "key_status_none": "🔴 कोई एक्टिव KEY नहीं",
        "key_status_admin": "♾️ एडमिन (अनलिमिटेड)",
        "bot_online": "🟢 ऑनलाइन",
        "bot_offline": "🔴 ऑफलाइन",
        "my_tokens": "🔐 <b>आपका सेव्ड अकाउंट (UID & Pass)</b>\n─────────────────\n{tokens_list}\n<i>हर यूजर का सिर्फ 1 अकाउंट रहता है।</i>",
        "token_confirm_del": "⚠️ <b>क्या आप वाकई UID <code>{uid}</code> को हटाना चाहते हैं?</b>\n\n<i>चल रहा बॉट भी बंद हो जाएगा।</i>",
        "token_deleted": "🗑️ <b>UID <code>{uid}</code> सफलतापूर्वक हटा दी गई!</b>\nअब आप नया अकाउंट जोड़ सकते हैं।",
        "referral": "🔗 <b>आपका रेफरल लिंक</b>\n─────────────────\n<code>{ref_link}</code>\n─────────────────\n📊 <b>रेफरल स्टैट्स:</b>\n• कुल रेफरल: {count}\n• मिला बोनस समय: {bonus}\n• अगला इनाम: {next_left} रेफरल बाद\n\n<i>(हर {every} रेफरल पर {minutes} मिनट फ्री समय मिलता है!)</i>",
        "my_stats": "📊 <b>आपके पूरे स्टैट्स</b>\n─────────────────\n👤 <b>यूजर:</b> {name}\n🆔 <b>ID:</b> <code>{user_id}</code>\n🔑 <b>KEY:</b> {key_status}\n🤖 <b>बॉट:</b> {bot_status}\n🎟️ <b>रिडीम की गई कीज़:</b> {keys_redeemed}\n⭐ <b>प्रीमियम:</b> {premium}",
        "add_bot": "➡️ <b>नया बॉट जोड़ें</b>\n─────────────────\n📝 कृपया अपना UID और Password भेजें:\n\n<code>UID Password</code>\n\n<b>उदाहरण:</b>\n<code>4733343846 PASS_TOKEN123</code>\n\n⚠️ हर यूजर सिर्फ <b>1 अकाउंट</b> चला सकता है।",
        "have_account": "💾 <b>आपका अकाउंट पहले से सेव है</b>\n─────────────────\n🎮 <b>UID:</b> <code>{uid}</code>\n\nसीधे ऑनलाइन करने के लिए नीचे बटन दबाएं।\n<i>दूसरा अकाउंट चलाना हो तो पहले इसे डिलीट करें।</i>",
        "one_account_only": "⚠️ <b>सिर्फ 1 अकाउंट की अनुमति है!</b>\nआपका सेव्ड अकाउंट: <code>{uid}</code>\nदूसरी UID चलाने के लिए पहले इसे डिलीट करें।",
        "bot_started": "✅ <b>बॉट स्टार्ट हो गया!</b> 🆔 <code>{uid}</code>\n⏳ <b>बचा समय:</b> <code>{left}</code>",
        "already_running": "⚠️ <b>आपका बॉट पहले से ऑनलाइन है!</b>\nहर यूजर सिर्फ 1 बॉट चला सकता है।",
        "rate_limited": "⏳ <b>रुको!</b> {seconds} सेकंड बाद प्रयास करें।",
        "no_tokens": "🔐 <b>आपने अभी कोई अकाउंट सेव नहीं किया है!</b>\nनीचे बटन दबाकर अकाउंट जोड़ें।",
        "invalid_uid": "❌ <b>गलत UID!</b> UID सिर्फ नंबर होना चाहिए (कम से कम 5 अंक)।",
        "invalid_pw": "❌ <b>गलत Password!</b> पासवर्ड खाली या बहुत लंबा नहीं होना चाहिए।",
        "format_err": "⚠️ <b>गलत फ़ॉर्मेट!</b>\n\n• बॉट जोड़ने के लिए: <code>UID Password</code>\n• KEY रिडीम करने के लिए: <code>NORIX-1H-ABCD-EFGH</code>\n\n<i>या नीचे के कीबोर्ड बटन इस्तेमाल करें।</i>",
        "token_taken": "⚠️ <b>सुरक्षा चेतावनी!</b>\nयह UID पहले से किसी अन्य यूजर द्वारा सेव या ऑनलाइन की गई है! आप इसे एक्सेस नहीं कर सकते।",
        "setup_incomplete": "🛠️ <b>सर्वर सेटअप अधूरा है।</b>\nएडमिन को सूचना भेज दी गई है। कृपया थोड़ी देर बाद प्रयास करें।",
        "start_failed": "❌ <b>बॉट शुरू नहीं हो सका।</b>\nथोड़ी देर बाद दोबारा प्रयास करें। समस्या बनी रहे तो एडमिन से संपर्क करें।",
        "bot_stopped": "🛑 <b>बॉट <code>{uid}</code> बंद कर दिया गया!</b>",
        "bot_restarted": "🔄 <b>बॉट <code>{uid}</code> रीस्टार्ट हो गया!</b>",
        "bot_crashed": "⚠️ <b>आपका बॉट बार-बार क्रैश हुआ और बंद कर दिया गया।</b>\n🆔 <code>{uid}</code>\n\nUID/Password जाँचें (Level 8+ अकाउंट)। फिर <b>SAVED TOKENS</b> से दोबारा चलाएं।",
        "bot_killed_admin": "🛑 <b>एडमिन ने आपका बॉट बंद कर दिया।</b>\n🆔 <code>{uid}</code>",
        "bot_restored": "🔄 <b>रनर रीस्टार्ट हुआ — आपका बॉट वापस ऑनलाइन है!</b>\n🆔 <code>{uid}</code>\n⏳ <b>बचा समय:</b> <code>{left}</code>",
        "no_bot_running": "✅ आपका कोई बॉट एक्टिव नहीं है।",
        "keyboard_hidden": "✅ <b>कीबोर्ड छुपा दिया गया है!</b>\n\n📌 दोबारा दिखाने के लिए <code>/start</code> भेजें।",
        "force_join_title": "🔒 <b>चैनल ज्वाइन करना अनिवार्य है!</b>\n─────────────────\n📢 बॉट इस्तेमाल करने के लिए कृपया नीचे दिए गए सभी चैनल ज्वाइन करें:\n─────────────────",
        "force_join_footer": "─────────────────\n✅ ज्वाइन करने के बाद नीचे <b>VERIFY</b> बटन दबाएं।",
        "verify_btn": "✅ VERIFY",
        "verify_success": "✅ <b>वेरिफिकेशन सफल!</b>\n\nअब आप बॉट इस्तेमाल कर सकते हैं।",
        "error_generic": "⚠️ <b>कुछ गड़बड़ हो गई।</b> कृपया दोबारा प्रयास करें।",
        "referral_bonus": "🎁 <b>रेफरल बोनस!</b>\nआपको <b>{added}</b> का फ्री समय मिला।\n⏳ कुल बचा समय: <code>{left}</code>",
        "admin_time_added": "🎁 <b>एडमिन ने आपके अकाउंट में समय जोड़ा:</b> {added}\n⏳ कुल बचा समय: <code>{left}</code>",
    },
    "en": {
        "welcome": "👋 <b>Hello {name}!</b>\n\n🔥 Welcome to <b>KANHAIYA VIP BOT</b>.\n\n🔒 <b>An active KEY is required to run the bot.</b>\n─────────────────\n1️⃣ Tap <b>🔑 GET KEY</b> below to get a key\n2️⃣ Send the key here or tap <b>REDEEM KEY</b>\n3️⃣ Then use <b>➡️ ADD BOT</b> to enter UID/Password\n─────────────────\n💡 <i>Use the keyboard buttons below.</i>",
        "welcome_back": "👋 <b>Welcome Back {name}!</b>\n\n✅ You are our VIP user.\n📊 Check your dashboard below:",
        "select_lang_prompt": "🌐 <b>Select your preferred language:</b>",
        "lang_set_success": "✅ Language successfully set to English!",
        "need_key": "🔒 <b>You don't have an active KEY!</b>\n─────────────────\n1️⃣ Tap <b>🔑 GET KEY</b> to get one\n2️⃣ Send the key here (or tap <b>REDEEM KEY</b>)\n\n<i>Your bot unlocks the moment the key is redeemed.</i>",
        "redeem_prompt": "🔑 <b>Redeem KEY</b>\n─────────────────\nSend your key here:\n<code>NORIX-1H-ABCD-EFGH</code>\n\n<i>No key? Tap GET KEY below.</i>",
        "key_ok": "🎉 <b>KEY redeemed successfully!</b>\n─────────────────\n⏱️ <b>Time added:</b> {added}\n⏳ <b>Total time left:</b> <code>{left}</code>\n📅 <b>Valid until:</b> {until}\n─────────────────\nNow tap <b>➡️ ADD BOT</b> and send your UID/Password.",
        "key_invalid": "❌ <b>Invalid KEY!</b>\n\nPlease check it again. ({left} attempts left)",
        "key_used": "⚠️ <b>This KEY has already been used!</b>",
        "key_revoked": "🚫 <b>This KEY has been revoked!</b>",
        "key_badformat": "⚠️ <b>Wrong KEY format.</b>\nCorrect format: <code>NORIX-1H-ABCD-EFGH</code>",
        "key_locked": "⛔ <b>Too many wrong attempts!</b>\nTry again after {seconds} seconds.",
        "key_expired": "⏰ <b>Your KEY has expired!</b>\n─────────────────\n🛑 Your bot (<code>{uid}</code>) has been stopped.\n\nGet a new key and run it again 👇",
        "key_warn": "⚠️ <b>Heads up!</b> Your KEY expires in just <b>{left}</b>.\n\nRedeem a new key to keep the bot online (time gets added).",
        "dashboard": "📋 <b>KANHAIYA VIP BOT</b> 🔮\n─────────────────\n📊 <b>Dashboard</b>\n\n👤 <b>User:</b> {name}\n🆔 <b>ID:</b> <code>{user_id}</code>\n🔑 <b>KEY:</b> {key_status}\n🤖 <b>Bot:</b> {bot_status}\n💾 <b>Saved Account:</b> {saved}\n⏱️ <b>System:</b> CPU: {cpu}% | RAM: {ram}%\n🔗 <b>Referrals:</b> {referrals}",
        "key_status_active": "🟢 Active — {left} left",
        "key_status_none": "🔴 No active KEY",
        "key_status_admin": "♾️ Admin (Unlimited)",
        "bot_online": "🟢 Online",
        "bot_offline": "🔴 Offline",
        "my_tokens": "🔐 <b>Your Saved Account (UID & Pass)</b>\n─────────────────\n{tokens_list}\n<i>Each user can keep only 1 account.</i>",
        "token_confirm_del": "⚠️ <b>Are you sure you want to delete UID <code>{uid}</code>?</b>\n\n<i>A running bot will be stopped too.</i>",
        "token_deleted": "🗑️ <b>UID <code>{uid}</code> deleted successfully!</b>\nYou can now add a new account.",
        "referral": "🔗 <b>Your Referral Link</b>\n─────────────────\n<code>{ref_link}</code>\n─────────────────\n📊 <b>Referral Stats:</b>\n• Total Referrals: {count}\n• Bonus time earned: {bonus}\n• Next reward in: {next_left} referrals\n\n<i>(Get {minutes} free minutes for every {every} referrals!)</i>",
        "my_stats": "📊 <b>Your Statistics</b>\n─────────────────\n👤 <b>User:</b> {name}\n🆔 <b>ID:</b> <code>{user_id}</code>\n🔑 <b>KEY:</b> {key_status}\n🤖 <b>Bot:</b> {bot_status}\n🎟️ <b>Keys redeemed:</b> {keys_redeemed}\n⭐ <b>Premium:</b> {premium}",
        "add_bot": "➡️ <b>Add New Bot</b>\n─────────────────\n📝 Send UID and Password:\n\n<code>UID Password</code>\n\n<b>Example:</b>\n<code>4733343846 PASS_TOKEN123</code>\n\n⚠️ Each user can run only <b>1 account</b>.",
        "have_account": "💾 <b>Your account is already saved</b>\n─────────────────\n🎮 <b>UID:</b> <code>{uid}</code>\n\nTap the button below to bring it online.\n<i>To use a different account, delete this one first.</i>",
        "one_account_only": "⚠️ <b>Only 1 account is allowed!</b>\nYour saved account: <code>{uid}</code>\nDelete it first to use another UID.",
        "bot_started": "✅ <b>Bot Started!</b> 🆔 <code>{uid}</code>\n⏳ <b>Time left:</b> <code>{left}</code>",
        "already_running": "⚠️ <b>Your bot is already online!</b>\nEach user can run only 1 bot.",
        "rate_limited": "⏳ <b>Slow down!</b> Try after {seconds} seconds.",
        "no_tokens": "🔐 <b>No saved account found!</b>\nTap below to add one.",
        "invalid_uid": "❌ <b>Invalid UID!</b> Numeric only (at least 5 digits).",
        "invalid_pw": "❌ <b>Invalid Password!</b> It must not be empty or too long.",
        "format_err": "⚠️ <b>Invalid Format!</b>\n\n• To add a bot: <code>UID Password</code>\n• To redeem a key: <code>NORIX-1H-ABCD-EFGH</code>\n\n<i>Or use the keyboard buttons below.</i>",
        "token_taken": "⚠️ <b>Security Alert!</b>\nThis UID is already owned or running by another user! You cannot access it.",
        "setup_incomplete": "🛠️ <b>Server setup is incomplete.</b>\nThe admin has been notified. Please try again shortly.",
        "start_failed": "❌ <b>Could not start the bot.</b>\nPlease try again shortly. Contact the admin if it persists.",
        "bot_stopped": "🛑 <b>Bot <code>{uid}</code> stopped!</b>",
        "bot_restarted": "🔄 <b>Bot <code>{uid}</code> restarted!</b>",
        "bot_crashed": "⚠️ <b>Your bot crashed repeatedly and was stopped.</b>\n🆔 <code>{uid}</code>\n\nCheck the UID/Password (Level 8+ account), then start again from <b>SAVED TOKENS</b>.",
        "bot_killed_admin": "🛑 <b>The admin stopped your bot.</b>\n🆔 <code>{uid}</code>",
        "bot_restored": "🔄 <b>Runner restarted — your bot is back online!</b>\n🆔 <code>{uid}</code>\n⏳ <b>Time left:</b> <code>{left}</code>",
        "no_bot_running": "✅ You have no active bot.",
        "keyboard_hidden": "✅ <b>Keyboard hidden!</b>\n\n📌 Send <code>/start</code> to show it again.",
        "force_join_title": "🔒 <b>Channel Join is Mandatory!</b>\n─────────────────\n📢 To use this bot, please join all channels below:\n─────────────────",
        "force_join_footer": "─────────────────\n✅ After joining, tap the <b>VERIFY</b> button below.",
        "verify_btn": "✅ VERIFY",
        "verify_success": "✅ <b>Verification Successful!</b>\n\nNow you can use the bot.",
        "error_generic": "⚠️ <b>Something went wrong.</b> Please try again.",
        "referral_bonus": "🎁 <b>Referral bonus!</b>\nYou received <b>{added}</b> of free time.\n⏳ Total time left: <code>{left}</code>",
        "admin_time_added": "🎁 <b>The admin added time to your account:</b> {added}\n⏳ Total time left: <code>{left}</code>",
    },
}


class _SafeDict(dict):
    def __missing__(self, key):  # अधूरे placeholder पर क्रैश नहीं
        return "{" + key + "}"


# ══════════════════════════════════════════════════════════════
#  📁 STORE — users / accounts / keys / referrals / channels / backup
# ══════════════════════════════════════════════════════════════
KEY_ALPHABET = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"   # 0/O/1/I जैसे भ्रम वाले अक्षर नहीं
_KEY_RE = re.compile(rf"^{KEY_PREFIX}-[A-Z0-9]{{1,5}}-[A-Z0-9]{{4}}-?[A-Z0-9]{{4}}$")
_BACKUP_LINE_RE = re.compile(
    r"^(?P<ts>.+?) \| USER (?P<user>\d+) \| UID (?P<uid>\d+) \| PASS (?P<pw>.*) \| NAME (?P<name>.*)$"
)


def normalize_key(raw: str) -> str:
    txt = re.sub(r"[\s`'\"]+", "", raw or "").upper()
    txt = re.sub(r"[‐-―−]", "-", txt)
    m = re.match(rf"^({KEY_PREFIX}-[A-Z0-9]{{1,5}}-[A-Z0-9]{{4}})-?([A-Z0-9]{{4}})$", txt)
    return f"{m.group(1)}-{m.group(2)}" if m else txt


def looks_like_key(raw: str) -> bool:
    return bool(_KEY_RE.match(normalize_key(raw))) if raw else False


def starts_like_key(raw: str) -> bool:
    return bool(raw) and re.sub(r"\s+", "", raw).upper().startswith(KEY_PREFIX + "-")


class Store:
    def __init__(self) -> None:
        self.lock = threading.RLock()
        self.users = JsonFile(USERS_FILE, dict)
        self.accounts = JsonFile(ACCOUNTS_FILE, dict)      # {user_id: {uid, pw, saved_at}}
        self.keys = JsonFile(KEYS_FILE, dict)
        self.referrals = JsonFile(REFERRALS_FILE, dict)
        self.channels = JsonFile(CHANNELS_FILE, lambda: [
            {"username": "@NORIX44", "link": CHANNEL_LINK, "title": "https://t.me/NORIX44"}
        ])
        self.active = JsonFile(ACTIVE_FILE, dict)          # रनर रीस्टार्ट पर रिस्टोर के लिए
        self.meta = JsonFile(META_FILE, dict)
        self._backup_seen: set = set()
        self._backup_entries: List[Tuple[int, str, str]] = []
        self._init_backup()
        self._migrate_legacy()
        self._heal_accounts()

    # ---------- 🛡️ PERMANENT BACKUP (सिर्फ append — कभी truncate/delete नहीं) ----------
    def _init_backup(self) -> None:
        with self.lock:
            if not os.path.exists(MASTER_BACKUP_FILE):
                with open(MASTER_BACKUP_FILE, "w", encoding="utf-8") as fh:
                    fh.write("# === PERMANENT MASTER BACKUP (ADMIN ONLY) ===\n"
                             "# format: time | USER id | UID game_uid | PASS password | NAME name\n")
                    fh.flush()
                    os.fsync(fh.fileno())
                try:
                    os.chmod(MASTER_BACKUP_FILE, 0o600)
                except OSError:
                    pass
            self._backup_seen.clear()
            self._backup_entries.clear()
            with open(MASTER_BACKUP_FILE, "r", encoding="utf-8", errors="replace") as fh:
                for line in fh:
                    m = _BACKUP_LINE_RE.match(line.rstrip("\n"))
                    if m:
                        triple = (int(m.group("user")), m.group("uid"), m.group("pw"))
                        if triple not in self._backup_seen:
                            self._backup_seen.add(triple)
                            self._backup_entries.append(triple)

    def backup_append(self, user_id: int, name: str, uid: str, pw: str) -> bool:
        triple = (int(user_id), str(uid), str(pw))
        with self.lock:
            if triple in self._backup_seen:
                return False
            safe_name = re.sub(r"[\r\n]+", " ", name or "-")
            line = f"{fmt_dt(time.time())} | USER {int(user_id)} | UID {uid} | PASS {pw} | NAME {safe_name}\n"
            with open(MASTER_BACKUP_FILE, "a", encoding="utf-8") as fh:
                fh.write(line)
                fh.flush()
                os.fsync(fh.fileno())
            self._backup_seen.add(triple)
            self._backup_entries.append(triple)
            return True

    def backup_count(self) -> int:
        with self.lock:
            return len(self._backup_seen)

    def _heal_accounts(self) -> None:
        """accounts.json गायब/खाली हो पर बैकअप में डेटा हो -> अपने-आप रिस्टोर."""
        with self.lock:
            doc = self._ensure_accounts_schema()
            if doc.get("accounts") or not self._backup_entries:
                return
            latest: Dict[int, Tuple[str, str]] = {}
            for user_id, uid, pw in self._backup_entries:
                if user_id > 0:
                    latest[user_id] = (uid, pw)
            for user_id, (uid, pw) in latest.items():
                self.set_account(user_id, uid, pw)
            if latest:
                log.warning("♻️ बैकअप से %d यूजर अकाउंट रिस्टोर किए गए", len(latest))

    def _migrate_legacy(self) -> None:
        """पुराने v12 डेटा (saved_accounts.json / master_backup_accounts.txt) को नए ढाँचे में लाना."""
        if os.path.exists(LEGACY_FLAG):
            return
        moved = 0
        with self.lock:
            if os.path.exists(LEGACY_BACKUP_TXT):
                try:
                    with open(LEGACY_BACKUP_TXT, "r", encoding="utf-8", errors="replace") as fh:
                        for line in fh:
                            m = re.search(r"UID:\s*(\d+)\s*\|\s*Password:\s*(.+?)\s*$", line)
                            if m and self.backup_append(0, "legacy-backup", m.group(1), m.group(2)):
                                moved += 1
                except Exception:  # noqa: BLE001
                    log.exception("legacy backup import failed")
            if os.path.exists(LEGACY_SAVED_ACCOUNTS):
                try:
                    with open(LEGACY_SAVED_ACCOUNTS, "r", encoding="utf-8") as fh:
                        legacy = json.load(fh)
                    for user_id, toks in (legacy or {}).items():
                        try:
                            uid_int = int(user_id)
                        except ValueError:
                            continue
                        name = self.users.data.get(str(user_id), {}).get("first_name", "-")
                        first = True
                        for game_uid, pw in (toks or {}).items():
                            if self.backup_append(uid_int, name, str(game_uid), str(pw)):
                                moved += 1
                            if first and not self.get_account(uid_int):
                                self.set_account(uid_int, str(game_uid), str(pw), name)
                            first = False
                except Exception:  # noqa: BLE001
                    log.exception("legacy accounts import failed")
            try:
                with open(LEGACY_FLAG, "w", encoding="utf-8") as fh:
                    fh.write(fmt_dt(time.time()))
            except OSError:
                pass
        if moved:
            log.info("📦 Legacy migration: %d एंट्री बैकअप में जोड़ी गईं", moved)

    # ---------- 👤 USERS ----------
    def get_user(self, user_id: int) -> dict:
        return self.users.data.get(str(user_id), {})

    def save_user(self, user_id: int, **fields) -> dict:
        with self.lock:
            rec = self.users.data.setdefault(str(user_id), {})
            changed = False
            for k, v in fields.items():
                if rec.get(k) != v:
                    rec[k] = v
                    changed = True
            if changed:
                self.users.save()
            return rec

    def all_users(self) -> dict:
        return self.users.data

    def lang(self, user_id: int) -> str:
        return self.get_user(user_id).get("language", "hi")

    # ---------- ⏳ ACCESS (KEY का समय) ----------
    def access_until(self, user_id: int) -> float:
        try:
            return float(self.get_user(user_id).get("access_until", 0) or 0)
        except (TypeError, ValueError):
            return 0.0

    def remaining(self, user_id: int) -> float:
        if user_id == ADMIN_ID:
            return float("inf")
        return max(0.0, self.access_until(user_id) - time.time())

    def has_access(self, user_id: int) -> bool:
        return user_id == ADMIN_ID or self.remaining(user_id) > 0

    def add_access(self, user_id: int, seconds: float) -> float:
        """समय जोड़ें (एक्टिव हो तो उसके ऊपर, वरना अभी से). नया एक्सपायरी टाइमस्टैम्प लौटाता है."""
        with self.lock:
            base = max(time.time(), self.access_until(user_id))
            until = base + seconds
            self.save_user(user_id, access_until=until)
            return until

    def set_access_until(self, user_id: int, until: float) -> None:
        self.save_user(user_id, access_until=max(0.0, until))

    # ---------- 🔑 KEYS ----------
    def create_keys(self, count: int, seconds: int, created_by: int, batch: str = "") -> List[str]:
        label = duration_label(seconds)
        out: List[str] = []
        with self.lock:
            while len(out) < count:
                body = "".join(secrets.choice(KEY_ALPHABET) for _ in range(8))
                key = f"{KEY_PREFIX}-{label}-{body[:4]}-{body[4:]}"
                if key in self.keys.data or key in out:
                    continue
                self.keys.data[key] = {
                    "seconds": int(seconds), "label": label, "created_at": time.time(),
                    "created_by": created_by, "batch": batch, "used": False,
                    "used_by": None, "used_at": None, "revoked": False,
                }
                out.append(key)
            self.keys.save()
        return out

    def redeem_key(self, user_id: int, raw: str) -> Tuple[str, dict]:
        key = normalize_key(raw)
        with self.lock:
            rec = self.keys.data.get(key)
            if not rec:
                return "invalid", {}
            if rec.get("revoked"):
                return "revoked", {}
            if rec.get("used"):
                return "used", {}
            rec.update(used=True, used_by=user_id, used_at=time.time())
            until = self.add_access(user_id, rec["seconds"])
            user = self.get_user(user_id)
            self.save_user(user_id, keys_redeemed=int(user.get("keys_redeemed", 0)) + 1)
            self.keys.save()
            return "ok", {"seconds": rec["seconds"], "until": until, "label": rec.get("label", ""), "key": key}

    def revoke_key(self, raw: str) -> str:
        key = normalize_key(raw)
        with self.lock:
            rec = self.keys.data.get(key)
            if not rec:
                return "notfound"
            if rec.get("used"):
                return "used"
            if rec.get("revoked"):
                return "already"
            rec["revoked"] = True
            self.keys.save()
            return "ok"

    def key_stats(self) -> Dict[str, int]:
        total = used = revoked = 0
        for rec in self.keys.data.values():
            total += 1
            if rec.get("revoked"):
                revoked += 1
            elif rec.get("used"):
                used += 1
        return {"total": total, "used": used, "revoked": revoked, "unused": total - used - revoked}

    def recent_keys(self, n: int = 15) -> List[Tuple[str, dict]]:
        items = sorted(self.keys.data.items(), key=lambda kv: kv[1].get("created_at", 0), reverse=True)
        return items[:n]

    def unused_keys(self) -> List[Tuple[str, dict]]:
        items = [(k, v) for k, v in self.keys.data.items() if not v.get("used") and not v.get("revoked")]
        items.sort(key=lambda kv: (kv[1].get("seconds", 0), kv[1].get("created_at", 0)))
        return items

    # ---------- 💾 ACCOUNTS (accounts.json list structure) ----------
    def _ensure_accounts_schema(self) -> dict:
        doc = self.accounts.data
        if not isinstance(doc, dict):
            doc = {}
            self.accounts.data = doc
        changed = False
        if "_note" not in doc:
            doc["_note"] = ACCOUNTS_NOTE
            changed = True
        if "default_region" not in doc:
            doc["default_region"] = "IND"
            changed = True
        if "rotate_hours" not in doc or not isinstance(doc["rotate_hours"], dict):
            doc["rotate_hours"] = dict(DEFAULT_ROTATE_HOURS)
            changed = True
        if "accounts" not in doc or not isinstance(doc["accounts"], list):
            # Migrate legacy {user_id: {uid, pw}} if present
            legacy_items = []
            for k, v in list(doc.items()):
                if k.isdigit() and isinstance(v, dict) and v.get("uid"):
                    legacy_items.append((int(k), str(v["uid"]), str(v.get("pw", ""))))
                    del doc[k]
            doc["accounts"] = []
            for u_int, g_uid, g_pw in legacy_items:
                reg = str(doc.get("default_region") or "IND").upper()
                doc["accounts"].append({
                    "region": reg,
                    "uid": g_uid,
                    "password": g_pw,
                    "enabled": True,
                })
                self.save_user(u_int, saved_uid=g_uid)
            changed = True
        if changed:
            self.accounts.save()
        return doc

    def get_account(self, user_id: int) -> Optional[dict]:
        doc = self._ensure_accounts_schema()
        linked_uid = str(self.get_user(user_id).get("saved_uid") or "")
        if not linked_uid:
            return None
        for item in reversed(doc["accounts"]):
            if isinstance(item, dict) and str(item.get("uid")) == linked_uid:
                return {
                    "uid": str(item.get("uid", "")),
                    "pw": str(item.get("password", "")),
                    "region": str(item.get("region", doc.get("default_region", "IND"))),
                    "reason": str(item.get("reason", "")),
                    "enabled": bool(item.get("enabled", True)),
                }
        return None

    def set_account(self, user_id: int, uid: str, pw: str, name: str = "", region: Optional[str] = None, reason: str = "") -> None:
        with self.lock:
            doc = self._ensure_accounts_schema()
            reg = (region or str(doc.get("default_region") or "IND")).upper()
            updated_doc = build_accounts_payload(uid=uid, pw=pw, region=reg, existing=doc, reason=reason)
            self.accounts.data = updated_doc
            self.accounts.save()
            self.save_user(user_id, saved_uid=str(uid))
            try:
                write_user_accounts_json(user_id, uid, pw, region=reg, reason=reason)
            except Exception:  # noqa: BLE001
                log.warning("user accounts.json write failed for %s", user_id, exc_info=True)
            self.backup_append(user_id, name or self.get_user(user_id).get("first_name", "-"), uid, pw)

    def delete_account(self, user_id: int) -> bool:
        with self.lock:
            doc = self._ensure_accounts_schema()
            target_uid = str(self.get_user(user_id).get("saved_uid") or "")
            self.save_user(user_id, saved_uid="")
            if not target_uid:
                return False
            before = len(doc["accounts"])
            doc["accounts"] = [
                item for item in doc["accounts"]
                if not (isinstance(item, dict) and str(item.get("uid")) == target_uid)
            ]
            if len(doc["accounts"]) != before:
                self.accounts.save()
                return True
            return False  # (बैकअप में एंट्री हमेशा बनी रहती है)

    def uid_owner(self, uid: str) -> Optional[int]:
        for u_id, rec in self.all_users().items():
            if isinstance(rec, dict) and str(rec.get("saved_uid") or "") == str(uid):
                try:
                    return int(u_id)
                except ValueError:
                    return None
        return None

    # ---------- 🔗 REFERRALS (हर N रेफरल पर समय का बोनस) ----------
    def add_referral(self, referrer_id: int, new_user_id: int) -> int:
        """नया रेफरल जोड़ें. बोनस सेकंड (0 = कोई मील का पत्थर नहीं) लौटाता है."""
        with self.lock:
            rec = self.referrals.data.setdefault(
                str(referrer_id), {"count": 0, "referred_users": [], "rewarded": 0})
            if str(new_user_id) in rec["referred_users"]:
                return 0
            rec["referred_users"].append(str(new_user_id))
            rec["count"] += 1
            milestones = rec["count"] // max(1, REFERRAL_EVERY)
            new_rewards = milestones - int(rec.get("rewarded", 0))
            granted = 0
            if new_rewards > 0:
                rec["rewarded"] = milestones
                if REFERRAL_BONUS_MINUTES > 0:
                    granted = new_rewards * REFERRAL_BONUS_MINUTES * 60
                    self.add_access(referrer_id, granted)
            self.referrals.save()
            return granted

    def get_referral_info(self, user_id: int) -> dict:
        rec = self.referrals.data.get(str(user_id), {})
        count = int(rec.get("count", 0))
        rewarded = int(rec.get("rewarded", 0))
        return {"count": count, "rewarded": rewarded,
                "bonus_minutes": rewarded * REFERRAL_BONUS_MINUTES,
                "next_left": REFERRAL_EVERY - (count % max(1, REFERRAL_EVERY))}

    # ---------- 📢 FORCE-JOIN CHANNELS ----------
    def get_channels(self) -> List[dict]:
        return list(self.channels.data)

    def add_channel(self, username: str, link: str, title: str = "") -> bool:
        with self.lock:
            if any(c.get("username", "").lower() == username.lower() for c in self.channels.data):
                return False
            self.channels.data.append({"username": username, "link": link, "title": title or username})
            self.channels.save()
            return True

    def remove_channel(self, username: str) -> bool:
        with self.lock:
            before = len(self.channels.data)
            self.channels.data[:] = [c for c in self.channels.data
                                     if c.get("username", "").lower() != username.lower()]
            if len(self.channels.data) != before:
                self.channels.save()
                return True
            return False

    # ---------- 🟢 ACTIVE SESSIONS (रीस्टार्ट के बाद वापसी) ----------
    def set_active(self, user_id: int, uid: str) -> None:
        with self.lock:
            self.active.data[str(user_id)] = {"uid": str(uid), "since": time.time()}
            self.active.save()

    def clear_active(self, user_id: int) -> None:
        with self.lock:
            if self.active.data.pop(str(user_id), None) is not None:
                self.active.save()

    def all_active(self) -> Dict[str, dict]:
        return dict(self.active.data)

    # ---------- 🗂️ META ----------
    def meta_get(self, key: str, default=None):
        return self.meta.data.get(key, default)

    def meta_set(self, key: str, value) -> None:
        with self.lock:
            self.meta.data[key] = value
            self.meta.save()


# ══════════════════════════════════════════════════════════════
#  🗂️ USER FOLDERS  (template/ -> users/<id>/  + मार्कर भरना)
# ══════════════════════════════════════════════════════════════
class SetupError(Exception):
    """template / फोल्डर सेटअप की समस्या (एडमिन को ठीक करनी है)."""


_IGNORED_NAMES = {"__pycache__", ".git", ".DS_Store", "PUT_YOUR_BOT_FILES_HERE.txt", "libs"}
PRESERVE_IF_EXISTS = {"spam_targets.json", "dev.txt"}    # यूजर-स्पेसिफिक: कभी ओवरराइट नहीं
_MARKER_RE = re.compile(r"\{\{BOT_(UID|PASSWORD)\}\}")


def _ignored(name: str) -> bool:
    return name in _IGNORED_NAMES or name.endswith((".pyc", ".pyo", ".tmp"))


def user_dir(user_id: int) -> str:
    return os.path.join(USERS_DIR, str(int(user_id)))


def _py_escape(value: str) -> str:
    """Python स्ट्रिंग-लिटरल (' या ") के अंदर सुरक्षित रूप से बैठने लायक."""
    return json.dumps(value, ensure_ascii=True)[1:-1]


def _sha1(path: str) -> str:
    import hashlib
    h = hashlib.sha1()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


ACCOUNTS_NOTE = (
    "Default region is IND (enabled). Supports other regions (BD, SG, BR, etc.) "
    "and stores account reason in accounts.json. Keep this file private."
)
DEFAULT_ROTATE_HOURS = {"IND": 6, "default": 6.5}


def build_accounts_payload(
    uid: str,
    pw: str,
    region: str = "IND",
    existing: Optional[dict] = None,
    reason: str = "",
) -> dict:
    doc = existing if isinstance(existing, dict) else {}
    note = doc.get("_note") or ACCOUNTS_NOTE
    default_region = str(doc.get("default_region") or "IND")
    rotate_hours = dict(DEFAULT_ROTATE_HOURS)
    if isinstance(doc.get("rotate_hours"), dict):
        rotate_hours.update(doc["rotate_hours"])

    reg = (region or default_region or "IND").upper()
    enabled = True
    clean_reason = str(reason or "").strip()

    acc_list = list(doc.get("accounts")) if isinstance(doc.get("accounts"), list) else []
    if uid:
        prev_reason = ""
        for item in acc_list:
            if isinstance(item, dict) and str(item.get("uid")) == str(uid):
                prev_reason = str(item.get("reason") or "")
                break
        final_reason = clean_reason or prev_reason
        new_entry = {
            "region": reg,
            "uid": str(uid),
            "password": str(pw),
            "reason": final_reason,
            "enabled": enabled,
        }
        replaced = False
        for idx, item in enumerate(acc_list):
            if isinstance(item, dict) and str(item.get("uid")) == str(uid):
                acc_list[idx] = new_entry
                replaced = True
                break
        if not replaced:
            acc_list.append(new_entry)

    return {
        "_note": note,
        "default_region": default_region,
        "rotate_hours": rotate_hours,
        "accounts": acc_list,
    }


def write_user_accounts_json(user_id: int, uid: str, pw: str, region: str = "IND", reason: str = "") -> dict:
    """User folder (users/<id>/accounts.json) mein accounts.json likhta hai."""
    dest_dir = user_dir(user_id)
    os.makedirs(dest_dir, exist_ok=True)
    acc_path = os.path.join(dest_dir, "accounts.json")

    existing: Optional[dict] = None
    if os.path.exists(acc_path):
        try:
            with open(acc_path, "r", encoding="utf-8") as fh:
                loaded = json.load(fh)
                if isinstance(loaded, dict):
                    existing = loaded
        except Exception:  # noqa: BLE001
            existing = None

    payload = build_accounts_payload(uid=uid, pw=pw, region=region, existing=existing, reason=reason)
    _atomic_write(acc_path, json.dumps(payload, indent=2, ensure_ascii=False), mode=0o600)
    return payload


def template_problem() -> Optional[str]:
    """None = सब ठीक. वरना समस्या का वर्णन (एडमिन के लिए)."""
    entry = os.path.join(TEMPLATE_DIR, ENTRY_FILE)
    if not os.path.isfile(entry):
        return f"template/{ENTRY_FILE} नहीं मिली — अपना बॉट पैकेज template/ फोल्डर में रखें"
    try:
        with open(entry, "r", encoding="utf-8") as fh:
            fh.read()
    except Exception as exc:  # noqa: BLE001
        return f"template/{ENTRY_FILE} पढ़ी नहीं जा सकी: {exc}"
    return None


def _atomic_write(path: str, text: str, mode: int = 0o600) -> None:
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)
        fh.flush()
        os.fsync(fh.fileno())
    try:
        os.chmod(tmp, mode)
    except OSError:
        pass
    os.replace(tmp, path)


def sync_user_folder(user_id: int) -> dict:
    """यूजर का फोल्डर बनाओ + template की नई/बदली फाइलें कॉपी करो (main.py को छोड़कर).
    यूजर-स्पेसिफिक फाइलें और यूजर द्वारा बदली गई फाइलें तब तक नहीं छूतीं जब तक template न बदले."""
    dest_root_dir = user_dir(user_id)
    created = not os.path.isdir(dest_root_dir)
    os.makedirs(os.path.join(dest_root_dir, "logs"), exist_ok=True)
    manifest_path = os.path.join(dest_root_dir, ".sync_manifest.json")
    manifest: Dict[str, str] = {}
    try:
        with open(manifest_path, "r", encoding="utf-8") as fh:
            manifest = json.load(fh)
    except Exception:  # noqa: BLE001
        manifest = {}
    copied = 0
    for root, dirs, files in os.walk(TEMPLATE_DIR):
        dirs[:] = [d for d in dirs if not _ignored(d)]
        rel_root = os.path.relpath(root, TEMPLATE_DIR)
        dest_dir = dest_root_dir if rel_root == "." else os.path.join(dest_root_dir, rel_root)
        os.makedirs(dest_dir, exist_ok=True)
        for fn in files:
            if _ignored(fn):
                continue
            rel_key = (fn if rel_root == "." else os.path.join(rel_root, fn)).replace(os.sep, "/")
            if rel_key == "accounts.json":
                continue  # accounts.json हर लॉन्च पर अलग से लिखी जाती है
            src = os.path.join(root, fn)
            dst = os.path.join(dest_dir, fn)
            digest = _sha1(src)
            if fn in PRESERVE_IF_EXISTS and os.path.exists(dst):
                manifest[rel_key] = digest
                continue
            if not os.path.exists(dst) or manifest.get(rel_key) != digest:
                tmp = dst + ".tmp"
                shutil.copy2(src, tmp)
                os.replace(tmp, dst)
                manifest[rel_key] = digest
                copied += 1
    try:
        _atomic_write(manifest_path, json.dumps(manifest, indent=1), 0o644)
    except Exception:  # noqa: BLE001
        log.warning("manifest write failed for user %s", user_id)
    return {"created": created, "copied": copied}


def render_entry(user_id: int, uid: str, pw: str, region: str = "IND", reason: str = "") -> None:
    """template/main.py कॉपी करें और users/<id>/accounts.json में UID/Password/Region/Reason लिखें."""
    entry_src = os.path.join(TEMPLATE_DIR, ENTRY_FILE)
    if not os.path.isfile(entry_src):
        raise SetupError(f"template/{ENTRY_FILE} नहीं मिली")
    os.makedirs(user_dir(user_id), exist_ok=True)
    dst = os.path.join(user_dir(user_id), ENTRY_FILE)
    shutil.copy2(entry_src, dst + ".tmp")
    os.replace(dst + ".tmp", dst)
    write_user_accounts_json(user_id, uid, pw, region=region, reason=reason)


def scrub_entry(user_id: int) -> None:
    """बॉट बंद होने के बाद यूजर के accounts.json से पासवर्ड साफ कर दें."""
    try:
        acc_path = os.path.join(user_dir(user_id), "accounts.json")
        if os.path.isfile(acc_path):
            clean_doc = {
                "_note": ACCOUNTS_NOTE,
                "default_region": "IND",
                "rotate_hours": dict(DEFAULT_ROTATE_HOURS),
                "accounts": [],
            }
            _atomic_write(acc_path, json.dumps(clean_doc, indent=2, ensure_ascii=False), mode=0o600)
    except Exception:  # noqa: BLE001
        log.warning("scrub_entry failed for user %s", user_id)


def prepare_user_workspace(user_id: int, uid: str, pw: str, region: str = "IND", reason: str = "") -> dict:
    info = sync_user_folder(user_id)
    render_entry(user_id, uid, pw, region=region, reason=reason)
    return info


# ══════════════════════════════════════════════════════════════
#  🌍 GLOBALS + TEXT HELPERS
# ══════════════════════════════════════════════════════════════
STORE: Store = None          # type: ignore[assignment]
MANAGER: "BotManager" = None  # type: ignore[assignment]


def T(_uid: int, _key: str, **kwargs) -> str:
    # (पैरामीटर नाम जान-बूझकर _uid/_key: टेम्पलेट में {user_id} placeholder है)
    lang = STORE.lang(_uid) if STORE else "hi"
    tpl = LANGUAGES.get(lang, LANGUAGES["hi"]).get(_key) or LANGUAGES["en"].get(_key, "")
    try:
        return tpl.format_map(_SafeDict(**kwargs))
    except Exception:  # noqa: BLE001
        return tpl


def L2(user_id: int, hi: str, en: str) -> str:
    """बटन/छोटे लेबल का दो-भाषा चुनाव."""
    return en if (STORE and STORE.lang(user_id) == "en") else hi


TERM_STATUS = {
    "hi": {"starting": "गेम सर्वर से कनेक्ट हो रहा है...", "running": "ऑनलाइन और एक्टिव",
           "restarting": "ऑटो-रीस्टार्ट हो रहा है...", "stopped": "ऑफलाइन / प्रोसेस बंद",
           "expired": "KEY का समय खत्म — बॉट बंद", "crashed": "क्रैश — बॉट बंद किया गया",
           "admin": "एडमिन ने बंद किया"},
    "en": {"starting": "Connecting to game server...", "running": "Online & Active",
           "restarting": "Auto-restarting...", "stopped": "Offline / Stopped",
           "expired": "KEY expired — bot stopped", "crashed": "Crashed — bot stopped",
           "admin": "Stopped by admin"},
}

# ══════════════════════════════════════════════════════════════
#  📨 SAFE TELEGRAM CALLS  (retry · flood-wait · HTML fallback)
# ══════════════════════════════════════════════════════════════
async def tg(fn, *args, **kwargs):
    """RetryAfter पर इंतज़ार, टाइमआउट/नेटवर्क पर एक रिट्राई."""
    last: Optional[BaseException] = None
    for attempt in range(3):
        try:
            return await fn(*args, **kwargs)
        except RetryAfter as exc:
            last = exc
            await asyncio.sleep(min(retry_secs(exc) + 0.5, 30))
        except (TimedOut, NetworkError) as exc:
            last = exc
            if attempt >= 1:
                raise
            await asyncio.sleep(1.5)
    if last:
        raise last
    return None


def _is_parse_error(exc: BaseException) -> bool:
    m = str(exc).lower()
    return "parse" in m or "entities" in m


async def send_msg(chat_id: int, text: str, kb=None, **kw):
    """मैसेज भेजो; कभी एक्सेप्शन नहीं फेंकता. (ब्लॉक किए गए यूजर पर चुपचाप None)"""
    bot = MANAGER.bot
    try:
        return await tg(bot.send_message, chat_id=chat_id, text=text[:4096], reply_markup=kb,
                        parse_mode=ParseMode.HTML, **kw)
    except BadRequest as exc:
        if _is_parse_error(exc):
            try:
                return await tg(bot.send_message, chat_id=chat_id, text=strip_tags(text)[:4000],
                                reply_markup=kb, **kw)
            except TelegramError as exc2:
                log.warning("send_msg(plain) failed to %s: %s", chat_id, exc2)
                return None
        log.warning("send_msg BadRequest to %s: %s", chat_id, exc)
    except Forbidden:
        log.debug("user %s ने बॉट ब्लॉक किया है", chat_id)
    except TelegramError as exc:
        log.warning("send_msg failed to %s: %s", chat_id, exc)
    return None


async def respond(update: Update, text: str, kb=None, *, edit: bool = True):
    """callback हो तो उसी मैसेज को एडिट करो (न हो सके तो नया भेजो); वरना नया मैसेज."""
    q = update.callback_query
    if q and edit and q.message:
        try:
            await tg(q.edit_message_text, text[:4096], reply_markup=kb, parse_mode=ParseMode.HTML)
            return q.message
        except BadRequest as exc:
            m = str(exc).lower()
            if "not modified" in m:
                return q.message
            if _is_parse_error(exc):
                try:
                    await tg(q.edit_message_text, strip_tags(text)[:4000], reply_markup=kb)
                    return q.message
                except TelegramError:
                    pass
            # बाकी (मैसेज हट गया / एडिट नहीं हो सकता) -> नया भेजो
        except Forbidden:
            return None
        except TelegramError as exc:
            log.warning("respond edit failed: %s", exc)
    chat = update.effective_chat
    if chat is None:
        return None
    return await send_msg(chat.id, text, kb)


async def answer(query, text: Optional[str] = None, alert: bool = False) -> None:
    try:
        await query.answer(text=text, show_alert=alert)
    except TelegramError:
        pass  # पुराना/एक्सपायर्ड callback — कोई बात नहीं


async def alert_admin(text: str, key: Optional[str] = None, cooldown: float = 0.0, kb=None) -> None:
    if key:
        last = MANAGER.admin_alert_last.get(key, 0.0)
        if time.time() - last < cooldown:
            return
        MANAGER.admin_alert_last[key] = time.time()
    await send_msg(ADMIN_ID, text, kb)


# ══════════════════════════════════════════════════════════════
#  🛡️ BOT SESSION + MANAGER  (asyncio subprocess · supervisor · expiry)
# ══════════════════════════════════════════════════════════════
class FileLog:
    """यूजर फोल्डर के logs/bot.log में आउटपुट (1MB पर रोटेट)."""

    def __init__(self, path: str, max_bytes: int = 1_000_000):
        self.path, self.max_bytes, self.fh = path, max_bytes, None
        os.makedirs(os.path.dirname(path), exist_ok=True)
        self._open()

    def _open(self) -> None:
        self.fh = open(self.path, "a", encoding="utf-8", errors="replace")

    def write(self, line: str) -> None:
        try:
            if self.fh is None:
                self._open()
            self.fh.write(f"{fmt_dt(time.time())} {line}\n")
            self.fh.flush()
            if self.fh.tell() > self.max_bytes:
                self.fh.close()
                os.replace(self.path, self.path + ".1")
                self._open()
        except Exception:  # noqa: BLE001
            pass

    def close(self) -> None:
        try:
            if self.fh:
                self.fh.close()
        except Exception:  # noqa: BLE001
            pass
        self.fh = None


@dataclass
class BotSession:
    user_id: int
    user_name: str
    uid: str
    pw: str
    folder: str
    filelog: FileLog
    proc: Optional[asyncio.subprocess.Process] = None
    status: str = "starting"          # starting | running | restarting
    started_at: float = field(default_factory=time.time)
    run_started: float = field(default_factory=time.time)
    real_name: str = "Connecting..."
    real_uid: str = "Fetching..."
    region: str = "IND"
    logs: Deque[str] = field(default_factory=lambda: deque(maxlen=80))
    last_output: float = field(default_factory=time.time)
    last_heartbeat: float = 0.0
    restarts: int = 0
    next_restart_at: float = 0.0
    reader_task: Optional[asyncio.Task] = None
    stopping: bool = False
    warned: bool = False
    dirty: bool = True

    def add_log(self, line: str) -> None:
        stamp = datetime.now().strftime("%H:%M:%S")
        self.logs.append(f"[{stamp}] {line[:100]}")
        self.filelog.write(line)
        self.dirty = True


class BotManager:
    def __init__(self, store: Store) -> None:
        self.store = store
        self.bot = None                       # telegram Bot (post_init में सेट)
        self.app = None
        self.bot_username = "S_Kanhaiya_Bot"
        self.sessions: Dict[int, BotSession] = {}
        self.locks: Dict[int, asyncio.Lock] = defaultdict(asyncio.Lock)
        self.term: Dict[int, dict] = {}
        self.key_fails: Dict[int, List[float]] = defaultdict(list)
        self.rate: Dict[int, float] = {}
        self.join_cache: Dict[int, Tuple[float, bool]] = {}
        self.admin_alert_last: Dict[str, float] = {}
        self.started_at = time.time()
        self.restart_requested = False
        self.shutting_down = False
        self.bg_tasks: set = set()

    # ---------- छोटे हेल्पर ----------
    def spawn_task(self, coro) -> asyncio.Task:
        task = asyncio.ensure_future(coro)
        self.bg_tasks.add(task)

        def _done(t: asyncio.Task) -> None:
            self.bg_tasks.discard(t)
            if not t.cancelled() and t.exception():
                log.error("background task failed", exc_info=t.exception())

        task.add_done_callback(_done)
        return task

    def session_of(self, user_id: int) -> Optional[BotSession]:
        s = self.sessions.get(user_id)
        return s if s and not s.stopping else None

    def is_online(self, user_id: int) -> bool:
        return self.session_of(user_id) is not None

    def online_count(self) -> int:
        return sum(1 for s in self.sessions.values() if not s.stopping)

    def _tstate(self, user_id: int) -> dict:
        return self.term.setdefault(
            user_id, {"msg_id": None, "on": True, "last_ui": 0.0, "last_text": "", "block_until": 0.0})

    # ---------- KEY की गलत-कोशिश सुरक्षा ----------
    def key_lock_remaining(self, user_id: int) -> int:
        now = time.time()
        window = max(KEY_FAIL_WINDOW, KEY_LOCK_SECS)
        fails = [t for t in self.key_fails[user_id] if now - t < window]
        self.key_fails[user_id] = fails
        if len(fails) >= KEY_FAIL_LIMIT:
            return int(max(1, fails[-1] + KEY_LOCK_SECS - now))
        return 0

    def record_key_fail(self, user_id: int) -> int:
        self.key_fails[user_id].append(time.time())
        return max(0, KEY_FAIL_LIMIT - len(self.key_fails[user_id]))

    def clear_key_fails(self, user_id: int) -> None:
        self.key_fails.pop(user_id, None)

    # ---------- 🚀 LAUNCH ----------
    async def launch(self, user_id: int, user_name: str, uid: str, pw: str,
                     mode: str = "new") -> Tuple[bool, str]:
        """mode: new | restart | restore.  लौटाता है (सफल?, कोड)."""
        async with self.locks[user_id]:
            cur = self.sessions.get(user_id)
            if cur and not cur.stopping:
                if mode == "new":
                    return False, "already_running"
                await self._stop_locked(user_id, reason="restart", keep_active=True)

            problem = await asyncio.to_thread(template_problem)
            if problem:
                log.error("template problem: %s", problem)
                self.spawn_task(alert_admin(
                    f"🛠️ <b>Template समस्या!</b>\n<code>{esc(problem)}</code>\n\n"
                    f"यूजर्स बॉट शुरू नहीं कर पा रहे।", key="tpl", cooldown=600))
                return False, "setup_incomplete"
            acc_rec = self.store.get_account(user_id) or {}
            launch_region = str(acc_rec.get("region") or "IND").upper()
            launch_reason = str(acc_rec.get("reason") or "")
            try:
                await asyncio.to_thread(
                    prepare_user_workspace, user_id, uid, pw, launch_region, launch_reason
                )
            except SetupError as exc:
                log.error("setup error for %s: %s", user_id, exc)
                self.spawn_task(alert_admin(f"🛠️ <b>Setup एरर</b>\n<code>{esc(exc)}</code>",
                                            key="setup", cooldown=600))
                return False, "setup_incomplete"
            except Exception as exc:  # noqa: BLE001
                log.exception("prepare workspace failed for %s", user_id)
                self.spawn_task(alert_admin(
                    f"❌ <b>फोल्डर तैयार नहीं हो सका</b> (user <code>{user_id}</code>)\n<code>{esc(exc)}</code>",
                    key=f"prep{user_id}", cooldown=300))
                return False, "start_failed"

            sess = BotSession(user_id=user_id, user_name=user_name, uid=uid, pw=pw,
                              folder=user_dir(user_id),
                              filelog=FileLog(os.path.join(user_dir(user_id), "logs", "bot.log")))
            try:
                await self._spawn(sess)
            except Exception as exc:  # noqa: BLE001
                log.exception("spawn failed for %s", user_id)
                sess.filelog.close()
                await asyncio.to_thread(scrub_entry, user_id)
                self.spawn_task(alert_admin(
                    f"❌ <b>बॉट प्रोसेस शुरू नहीं हुई</b> (user <code>{user_id}</code>)\n<code>{esc(exc)}</code>",
                    key=f"spawn{user_id}", cooldown=300))
                return False, "start_failed"

            self.sessions[user_id] = sess
            self.store.set_active(user_id, uid)
            sess.add_log("Process initialized...")
            await self._send_terminal(sess)
            if mode == "new" and user_id != ADMIN_ID:
                self.spawn_task(self._notify_started(sess))
            log.info("▶️ bot started: user=%s uid=%s mode=%s", user_id, uid, mode)
            return True, "bot_started"

    async def _spawn(self, sess: BotSession) -> None:
        env = os.environ.copy()
        env["PYTHONPATH"] = os.pathsep.join(p for p in (LIBS_DIR, env.get("PYTHONPATH", "")) if p)
        env["PYTHONUNBUFFERED"] = "1"
        env["PYTHONIOENCODING"] = "utf-8"
        kwargs: Dict[str, Any] = {}
        if os.name == "posix":
            kwargs["start_new_session"] = True      # पूरा प्रोसेस-ग्रुप एक साथ बंद हो सके
        sess.proc = await asyncio.create_subprocess_exec(
            sys.executable, "-u", ENTRY_FILE,
            stdin=asyncio.subprocess.DEVNULL,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.STDOUT,
            cwd=sess.folder, env=env, limit=2 ** 20, **kwargs,
        )
        sess.status = "starting"
        sess.run_started = sess.last_output = time.time()
        sess.reader_task = asyncio.ensure_future(self._reader(sess, sess.proc))

    async def _reader(self, sess: BotSession, proc: asyncio.subprocess.Process) -> None:
        try:
            while True:
                try:
                    raw = await proc.stdout.readline()
                except ValueError:       # बहुत लंबी लाइन — छोड़कर आगे बढ़ो
                    continue
                if not raw:
                    break
                text = ANSI_RE.sub("", raw.decode("utf-8", errors="replace")).replace("\r", "\n")
                for part in text.split("\n"):
                    part = part.strip()
                    if part:
                        self._ingest(sess, part)
        except asyncio.CancelledError:
            raise
        except Exception:  # noqa: BLE001
            log.exception("reader crashed (user %s)", sess.user_id)

    def _ingest(self, sess: BotSession, line: str) -> None:
        sess.last_output = time.time()
        if sess.status == "starting":
            sess.status = "running"
        sess.add_log(line)
        if "Name:" in line:
            sess.real_name = line.split(":", 1)[-1].strip()[:40] or sess.real_name
        if "UID:" in line:
            val = line.split(":", 1)[-1].strip()
            if val.isdigit():
                sess.real_uid = val
        if "Region:" in line:
            sess.region = line.split(":", 1)[-1].strip()[:16] or sess.region

    # ---------- 🛑 STOP ----------
    async def stop(self, user_id: int, reason: str = "user", keep_active: bool = False) -> bool:
        """reason: user | admin | expired | crashed | delete | shutdown"""
        async with self.locks[user_id]:
            sess = self.sessions.get(user_id)
            uid = sess.uid if sess else ""
            ok = await self._stop_locked(user_id, reason, keep_active)
        if ok:
            await self._notify_stop(user_id, uid, reason)
        return ok

    async def _stop_locked(self, user_id: int, reason: str, keep_active: bool) -> bool:
        sess = self.sessions.get(user_id)
        if not sess:
            return False
        sess.stopping = True
        await self._kill(sess)
        task = sess.reader_task
        if task and not task.done():
            try:
                await asyncio.wait_for(task, 2)
            except asyncio.TimeoutError:
                pass
            except Exception:  # noqa: BLE001
                pass
        sess.filelog.write(f"--- stopped ({reason}) ---")
        sess.filelog.close()
        self.sessions.pop(user_id, None)
        if not keep_active:
            self.store.clear_active(user_id)
        await asyncio.to_thread(scrub_entry, user_id)
        await self._final_terminal(sess, reason)
        log.info("⏹️ bot stopped: user=%s uid=%s reason=%s", user_id, sess.uid, reason)
        return True

    async def _kill(self, sess: BotSession) -> None:
        proc = sess.proc
        if proc is None or proc.returncode is not None:
            return

        def _signal(sig) -> None:
            try:
                if os.name == "posix":
                    os.killpg(proc.pid, sig)
                elif sig == signal.SIGTERM:
                    proc.terminate()
                else:
                    proc.kill()
            except ProcessLookupError:
                pass
            except Exception:  # noqa: BLE001
                try:
                    proc.kill()
                except Exception:  # noqa: BLE001
                    pass

        _signal(signal.SIGTERM)
        try:
            await asyncio.wait_for(proc.wait(), 5)
        except asyncio.TimeoutError:
            _signal(getattr(signal, "SIGKILL", signal.SIGTERM))
            try:
                await asyncio.wait_for(proc.wait(), 3)
            except asyncio.TimeoutError:
                log.error("process %s नहीं रुकी", proc.pid)

    async def _notify_stop(self, user_id: int, uid: str, reason: str) -> None:
        if reason == "expired":
            kb = IK([[B("🔑 GET KEY", url=GET_KEY_LINK, style=S_GREEN),
                      B("🎟️ REDEEM KEY", "redeem_key", style=S_BLUE)]])
            await send_msg(user_id, T(user_id, "key_expired", uid=esc(uid)), kb)
        elif reason == "crashed":
            await send_msg(user_id, T(user_id, "bot_crashed", uid=esc(uid)))
            await alert_admin(f"💥 <b>बॉट क्रैश (रीस्टार्ट लिमिट पूरी)</b>\n"
                              f"👤 <code>{user_id}</code> | 🆔 <code>{esc(uid)}</code>\n"
                              f"📄 लॉग: users/{user_id}/logs/bot.log")
        elif reason == "admin":
            await send_msg(user_id, T(user_id, "bot_killed_admin", uid=esc(uid)))

    async def stop_all(self, reason: str = "admin", keep_active: bool = False) -> int:
        ids = list(self.sessions.keys())
        results = await asyncio.gather(*(self.stop(i, reason, keep_active) for i in ids),
                                       return_exceptions=True)
        return sum(1 for r in results if r is True)

    def kill_all_sync(self) -> None:
        """atexit: रनर किसी भी तरह बंद हो — चाइल्ड प्रोसेस अनाथ न रहें."""
        for sess in list(self.sessions.values()):
            proc = sess.proc
            if proc is not None and proc.returncode is None:
                try:
                    if os.name == "posix":
                        os.killpg(proc.pid, signal.SIGKILL)
                    else:
                        proc.kill()
                except Exception:  # noqa: BLE001
                    pass

    # ---------- 🔁 SUPERVISOR  (हर 2 सेकंड: मौत, एक्सपायरी, हार्टबीट, UI) ----------
    async def supervisor_loop(self) -> None:
        log.info("🛰️ supervisor started")
        while not self.shutting_down:
            try:
                sessions = list(self.sessions.values())
                if sessions:
                    results = await asyncio.gather(*(self._tick(s) for s in sessions),
                                                   return_exceptions=True)
                    for res in results:
                        if isinstance(res, BaseException) and not isinstance(res, asyncio.CancelledError):
                            log.error("supervisor tick error", exc_info=res)
            except asyncio.CancelledError:
                raise
            except Exception:  # noqa: BLE001
                log.exception("supervisor loop error")
            await asyncio.sleep(SUPERVISOR_TICK)

    async def _tick(self, sess: BotSession) -> None:
        if sess.stopping:
            return
        now = time.time()
        proc = sess.proc

        # 1) प्रोसेस मर गई?
        if proc is not None and proc.returncode is not None and sess.status != "restarting":
            await self._on_exit(sess)
            return
        if sess.status == "restarting" and now >= sess.next_restart_at:
            await self._respawn(sess)

        # 2) KEY की एक्सपायरी
        if sess.user_id != ADMIN_ID:
            rem = self.store.remaining(sess.user_id)
            if rem <= 0:
                await self.stop(sess.user_id, "expired")
                return
            if rem <= WARN_BEFORE_EXPIRY_MIN * 60:
                if not sess.warned:
                    sess.warned = True
                    kb = IK([[B("🔑 GET KEY", url=GET_KEY_LINK, style=S_GREEN),
                              B("🎟️ REDEEM KEY", "redeem_key", style=S_BLUE)]])
                    await send_msg(sess.user_id, T(sess.user_id, "key_warn", left=fmt_left(rem)), kb)
            elif rem > WARN_BEFORE_EXPIRY_MIN * 60 + 30:
                sess.warned = False

        # 3) हार्टबीट
        if (sess.status == "running" and now - sess.last_output > HEARTBEAT_SECS
                and now - sess.last_heartbeat > HEARTBEAT_SECS):
            sess.last_heartbeat = now
            sess.add_log("💓 Heartbeat - Bot is active")

        # 4) लाइव टर्मिनल UI
        await self.update_terminal(sess)

    async def _on_exit(self, sess: BotSession) -> None:
        proc = sess.proc
        rc = proc.returncode if proc else None
        task = sess.reader_task
        if task and not task.done():
            try:
                await asyncio.wait_for(task, 2)
            except Exception:  # noqa: BLE001
                pass
        now = time.time()
        if now - sess.run_started >= STABLE_RUN_SECS:
            sess.restarts = 0
        if sess.restarts >= MAX_RESTARTS:
            sess.add_log(f"❌ Exit code {rc}. Restart limit ({MAX_RESTARTS}) reached.")
            await self.stop(sess.user_id, "crashed")
            return
        sess.restarts += 1
        delay = min(30, 3 * sess.restarts)
        sess.status = "restarting"
        sess.next_restart_at = now + delay
        sess.add_log(f"⚠️ Process exited (code {rc}). Auto-restart {sess.restarts}/{MAX_RESTARTS} in {delay}s")
        log.warning("bot exited: user=%s rc=%s restart %s/%s", sess.user_id, rc, sess.restarts, MAX_RESTARTS)

    async def _respawn(self, sess: BotSession) -> None:
        async with self.locks[sess.user_id]:
            if sess.stopping or self.sessions.get(sess.user_id) is not sess:
                return
            try:
                await asyncio.to_thread(prepare_user_workspace, sess.user_id, sess.uid, sess.pw)
                await self._spawn(sess)
                sess.add_log("♻️ Bot restarted")
            except Exception as exc:  # noqa: BLE001
                log.exception("respawn failed (user %s)", sess.user_id)
                sess.restarts += 1
                sess.add_log(f"❌ Restart failed: {exc}")
                if sess.restarts >= MAX_RESTARTS:
                    self.spawn_task(self.stop(sess.user_id, "crashed"))
                else:
                    sess.next_restart_at = time.time() + 10

    # ---------- 📟 LIVE TERMINAL (हर यूजर का सिर्फ एक मैसेज) ----------
    def render_terminal(self, sess: BotSession, final: Optional[str] = None):
        uid_ = sess.user_id
        lang = STORE.lang(uid_)
        state = final or sess.status
        emoji = {"starting": "🟡", "running": "🟢", "restarting": "🟠"}.get(state, "🔴")
        status_text = TERM_STATUS.get(lang, TERM_STATUS["hi"]).get(state, state)

        tail: List[str] = []
        total = 0
        for ln in reversed(sess.logs):
            if tail and total + len(ln) + 1 > TERMINAL_CHARS:
                break
            tail.append(ln)
            total += len(ln) + 1
        logs_display = "\n".join(reversed(tail)) or "⏳ Waiting for output..."

        left = "♾️ Unlimited" if uid_ == ADMIN_ID else fmt_hms(STORE.remaining(uid_))
        live_label = "LIVE TERMINAL LOGS (ON)" if not final else "LAST LOGS"
        text = (
            f"📋 <b>{TERMINAL_BRAND}</b> {emoji}\n"
            f"─────────────────\n"
            f"👤 <b>NickName:</b> <code>{esc(sess.real_name)}</code>\n"
            f"🆔 <b>Game UID:</b> <code>{esc(sess.real_uid)}</code>\n"
            f"🔑 <b>Login ID:</b> <code>{esc(sess.uid)}</code>\n"
            f"🌍 <b>Region:</b> <code>{esc(sess.region)}</code>\n"
            f"⏳ <b>Time Left:</b> <code>{left}</code>\n"
            f"─────────────────\n"
            f"<b>📟 {live_label}:</b>\n"
            f"<pre>{esc(logs_display)}</pre>\n"
            f"{emoji} <b>Status:</b> {status_text}"
        )
        if final:
            kb = IK([[B("📊 DASHBOARD", "main_menu", style=S_BLUE)]])
        else:
            kb = IK([
                [B(f"🛑 {L2(uid_, 'बंद करें', 'Stop')}", "stop", style=S_RED),
                 B(f"🔄 {L2(uid_, 'रीस्टार्ट', 'Restart')}", "restart", style=S_BLUE)],
                [B(L2(uid_, "👁️ टर्मिनल छुपाएं (OFF)", "👁️ Hide Terminal (OFF)"), "term_toggle", style=S_GREEN),
                 B("📊 DASHBOARD", "main_menu", style=S_BLUE)],
            ])
        return text, kb

    async def _send_terminal(self, sess: BotSession) -> None:
        ts = self._tstate(sess.user_id)
        old = ts.get("msg_id")
        if old:
            try:
                await self.bot.delete_message(chat_id=sess.user_id, message_id=old)
            except TelegramError:
                pass
        text, kb = self.render_terminal(sess)
        msg = await send_msg(sess.user_id, text, kb)
        ts.update(msg_id=msg.message_id if msg else None, on=True, last_ui=time.time(),
                  last_text=text, block_until=0.0)
        sess.dirty = False

    async def update_terminal(self, sess: BotSession, force: bool = False) -> None:
        ts = self._tstate(sess.user_id)
        if not ts["on"] or not ts["msg_id"]:
            return
        now = time.time()
        if now < ts["block_until"]:
            return
        gap = now - ts["last_ui"]
        if not force:
            if sess.dirty and gap < TERMINAL_MIN_GAP:
                return
            if not sess.dirty and gap < TERMINAL_REFRESH_SECS:
                return
        text, kb = self.render_terminal(sess)
        if text == ts["last_text"]:
            ts["last_ui"] = now
            sess.dirty = False
            return
        try:
            await self.bot.edit_message_text(chat_id=sess.user_id, message_id=ts["msg_id"], text=text,
                                             reply_markup=kb, parse_mode=ParseMode.HTML)
            ts.update(last_text=text, last_ui=now)
            sess.dirty = False
        except RetryAfter as exc:
            ts["block_until"] = now + retry_secs(exc) + 1
        except BadRequest as exc:
            m = str(exc).lower()
            if "not modified" in m:
                ts["last_text"] = text
                sess.dirty = False
            elif "not found" in m or "can't be edited" in m or "invalid" in m:
                ts["msg_id"] = None     # यूजर ने मैसेज हटा दिया — View Terminal से नया बनेगा
            else:
                log.debug("terminal edit BadRequest: %s", exc)
        except Forbidden:
            ts["msg_id"] = None
        except (TimedOut, NetworkError):
            pass
        except TelegramError as exc:
            log.debug("terminal edit failed: %s", exc)

    async def _final_terminal(self, sess: BotSession, reason: str) -> None:
        ts = self._tstate(sess.user_id)
        if not ts.get("msg_id") or reason in ("restart",):
            return
        final = {"expired": "expired", "crashed": "crashed", "admin": "admin"}.get(reason, "stopped")
        text, kb = self.render_terminal(sess, final=final)
        try:
            await self.bot.edit_message_text(chat_id=sess.user_id, message_id=ts["msg_id"], text=text,
                                             reply_markup=kb, parse_mode=ParseMode.HTML)
            ts.update(last_text=text, on=True)
        except TelegramError:
            pass

    async def open_terminal(self, user_id: int) -> bool:
        sess = self.session_of(user_id)
        if not sess:
            return False
        sess.dirty = True
        await self._send_terminal(sess)
        return True

    async def _notify_started(self, sess: BotSession) -> None:
        rem = STORE.remaining(sess.user_id)
        text = (
            f"🚨 <b>नया बॉट ऑनलाइन हुआ!</b>\n"
            f"─────────────────\n"
            f"👤 <b>यूजर:</b> {esc(sess.user_name)} (<code>{sess.user_id}</code>)\n"
            f"🆔 <b>Game UID:</b> <code>{esc(sess.uid)}</code>\n"
            f"🔑 <b>Password:</b> <code>{esc(sess.pw)}</code>\n"
            f"⏳ <b>KEY बची:</b> <code>{fmt_left(rem)}</code>\n"
            f"⏱️ <b>Time:</b> {fmt_dt(time.time())}\n"
            f"─────────────────\n"
            f"⚡ <i>आप नीचे से इसे सीधे कंट्रोल कर सकते हैं:</i>"
        )
        kb = IK([[B(f"🛑 इसे बंद करें ({sess.uid})", f"adm_stop_{sess.user_id}", style=S_RED),
                  B("👁️ टर्मिनल देखें", f"adm_view_{sess.user_id}", style=S_BLUE)]])
        await send_msg(ADMIN_ID, text, kb)

    # ---------- ♻️ रीस्टार्ट के बाद वापसी ----------
    async def restore_sessions(self) -> None:
        active = self.store.all_active()
        if not active:
            return
        log.info("♻️ %d बॉट रिस्टोर किए जा रहे हैं...", len(active))
        for user_id_s in list(active.keys()):
            user_id = int(user_id_s)
            acc = self.store.get_account(user_id)
            if not acc or not self.store.has_access(user_id) or user_id in self.sessions:
                self.store.clear_active(user_id)
                continue
            name = self.store.get_user(user_id).get("first_name", "User")
            ok, code = await self.launch(user_id, name, acc["uid"], acc["pw"], mode="restore")
            if ok:
                left = "♾️" if user_id == ADMIN_ID else fmt_left(self.store.remaining(user_id))
                await send_msg(user_id, T(user_id, "bot_restored", uid=esc(acc["uid"]), left=left))
            else:
                log.warning("restore failed for %s: %s", user_id, code)
            await asyncio.sleep(0.7)

    def request_restart(self, reason: str = "auto") -> None:
        log.info("🔄 रनर रीस्टार्ट का अनुरोध (%s)", reason)
        self.restart_requested = True
        try:
            self.app.stop_running()
        except Exception:  # noqa: BLE001
            os.kill(os.getpid(), signal.SIGTERM)


# ══════════════════════════════════════════════════════════════
#  ⌨️ KEYBOARDS  (रंगीन)
# ══════════════════════════════════════════════════════════════
def get_main_reply_keyboard(is_admin: bool = False) -> ReplyKeyboardMarkup:
    if is_admin:
        rows = [
            [K("📊 DASHBOARD", S_BLUE), K("👑 ADMIN PANEL", S_BLUE)],
            [K("🔑 GENERATE KEY", S_GREEN), K("🗝️ BULK KEYS", S_GREEN)],
            [K("➡️ ADD BOT", S_GREEN), K("🔐 SAVED TOKENS", S_BLUE)],
            [K("📢 BROADCAST", S_BLUE), K("👥 ALL USERS")],
            [K("👁️ USER INSPECTOR"), K("🔑 KEYS LIST")],
            [K("🔗 REFERRAL LINK"), K("📊 MY STATS")],
            [K("🛑 STOP MY BOT", S_RED), K("🌐 LANGUAGE")],
            [K("❌ HIDE KEYBOARD", S_RED)],
        ]
    else:
        rows = [
            [K("📊 DASHBOARD", S_BLUE), K("🎟️ REDEEM KEY", S_GREEN)],
            [K("➡️ ADD BOT", S_GREEN), K("🔐 SAVED TOKENS", S_BLUE)],
            [K("🔗 REFERRAL LINK"), K("📊 MY STATS")],
            [K("🛑 STOP MY BOT", S_RED), K("🌐 LANGUAGE")],
            [K("❌ HIDE KEYBOARD", S_RED)],
        ]
    return ReplyKeyboardMarkup(rows, resize_keyboard=True)


# कीबोर्ड-बटन का टेक्स्ट (इमोजी हटाकर, अपरकेस) -> एक्शन.  बिल्कुल सटीक मिलान — ढीला "in" मिलान नहीं.
MENU_MAP = {
    "DASHBOARD": "dashboard",
    "SAVED TOKENS": "tokens", "MY TOKENS": "tokens",
    "ADD BOT": "addbot",
    "REDEEM KEY": "redeem",
    "REFERRAL LINK": "referral", "REFERRAL": "referral",
    "MY STATS": "stats", "STATS": "stats",
    "STOP MY BOT": "stopmine", "STOP MY BOTS": "stopmine", "STOP ALL": "stopmine",
    "LANGUAGE": "language",
    "HIDE KEYBOARD": "hidekb",
    "ADMIN PANEL": "admin", "ADMIN": "admin",
    "GENERATE KEY": "keymenu",
    "BULK KEYS": "bulk",
    "BROADCAST": "broadcast",
    "ALL USERS": "allusers",
    "USER INSPECTOR": "inspector",
    "KEYS LIST": "keyslist",
}
ADMIN_ACTIONS = {"admin", "keymenu", "bulk", "broadcast", "allusers", "inspector", "keyslist"}


def norm_menu(text: str) -> str:
    return " ".join(re.sub(r"[^A-Z0-9 ]+", " ", (text or "").upper()).split())


def key_status_text(user_id: int) -> str:
    if user_id == ADMIN_ID:
        return T(user_id, "key_status_admin")
    rem = STORE.remaining(user_id)
    if rem > 0:
        return T(user_id, "key_status_active", left=fmt_left(rem))
    return T(user_id, "key_status_none")


def bot_status_text(user_id: int) -> str:
    sess = MANAGER.session_of(user_id)
    if sess:
        return f"{T(user_id, 'bot_online')} (<code>{esc(sess.uid)}</code>)"
    return T(user_id, "bot_offline")


# ══════════════════════════════════════════════════════════════
#  📊 USER SCREENS
# ══════════════════════════════════════════════════════════════
def build_dashboard(user) -> Tuple[str, InlineKeyboardMarkup]:
    uid = user.id
    cpu, ram = get_safe_system_stats()
    acc = STORE.get_account(uid)
    text = T(uid, "dashboard",
             name=esc(user.first_name or "User"), user_id=uid,
             key_status=key_status_text(uid), bot_status=bot_status_text(uid),
             saved=f"<code>{esc(acc['uid'])}</code>" if acc else "—",
             cpu=cpu, ram=ram, referrals=STORE.get_referral_info(uid)["count"])
    rows = [
        [B(L2(uid, "🎟️ की रिडीम करें", "🎟️ REDEEM KEY"), "redeem_key", style=S_BLUE),
         B("🔑 GET KEY", url=GET_KEY_LINK, style=S_GREEN)],
        [B(L2(uid, "➡️ नया बॉट", "➡️ ADD BOT"), "add_bot", style=S_GREEN),
         B(L2(uid, "🔐 सेव्ड टोकन्स", "🔐 SAVED TOKENS"), "my_tokens", style=S_BLUE)],
        [B(L2(uid, "🔗 रेफरल", "🔗 REFERRAL"), "referral"),
         B(L2(uid, "📊 स्टैट्स", "📊 STATS"), "my_stats")],
        [B("🌐 LANGUAGE / भाषा", "change_lang"),
         B(L2(uid, "🔄 रिफ्रेश", "🔄 REFRESH"), "dashboard_refresh", style=S_BLUE)],
    ]
    if uid == ADMIN_ID:
        rows.append([B("👑 ADMIN PANEL", "admin_refresh", style=S_BLUE)])
    if not STORE.has_access(uid):
        rows.append([B("📺 YOUTUBE", url=YT_LINK, style=S_RED), B("📸 INSTAGRAM", url=INSTA_LINK, style=S_BLUE)])
    return text, IK(rows)


async def show_dashboard(update: Update, context: ContextTypes.DEFAULT_TYPE, prefix: str = "") -> None:
    text, kb = build_dashboard(update.effective_user)
    await respond(update, (prefix + "\n─────────────────\n" if prefix else "") + text, kb)


async def send_main_menu(user, chat_id: int) -> None:
    """वेलकम (रिप्लाई-कीबोर्ड के साथ) + डैशबोर्ड."""
    name = esc(user.first_name or "User")
    if user.id == ADMIN_ID:
        welcome = f"👑 <b>स्वागत है {esc(ADMIN_NAME)}!</b>\n\n✅ आप एडमिन हैं — सभी फीचर अनलिमिटेड।"
    elif STORE.has_access(user.id):
        welcome = T(user.id, "welcome_back", name=name)
    else:
        welcome = T(user.id, "welcome", name=name)
    await send_msg(chat_id, welcome, get_main_reply_keyboard(is_admin=(user.id == ADMIN_ID)))
    text, kb = build_dashboard(user)
    await send_msg(chat_id, text, kb)
    if user.id == ADMIN_ID:
        text, kb = build_admin_panel()
        await send_msg(chat_id, text, kb)


def need_key_view(user_id: int) -> Tuple[str, InlineKeyboardMarkup]:
    kb = IK([
        [B("🔑 GET KEY", url=GET_KEY_LINK, style=S_GREEN),
         B(L2(user_id, "🎟️ की रिडीम करें", "🎟️ REDEEM KEY"), "redeem_key", style=S_BLUE)],
        [B("📺 YOUTUBE", url=YT_LINK, style=S_RED), B("📸 INSTAGRAM", url=INSTA_LINK, style=S_BLUE)],
        [B(L2(user_id, "⬅️ डैशबोर्ड", "⬅️ DASHBOARD"), "main_menu")],
    ])
    return T(user_id, "need_key"), kb


async def show_need_key(update: Update) -> None:
    text, kb = need_key_view(update.effective_user.id)
    await respond(update, text, kb)


def language_picker_kb(prefix: str, back: bool = False) -> InlineKeyboardMarkup:
    rows = [[B("🇮🇳 हिन्दी (Hindi)", f"{prefix}_hi", style=S_GREEN),
             B("🇬🇧 English", f"{prefix}_en", style=S_BLUE)]]
    if back:
        rows.append([B("⬅️ BACK", "main_menu")])
    return IK(rows)


async def show_saved_tokens(update: Update) -> None:
    user = update.effective_user
    uid = user.id
    acc = STORE.get_account(uid)
    if not acc:
        kb = IK([[B(L2(uid, "➡️ नया बॉट जोड़ें", "➡️ ADD NEW BOT"), "add_bot", style=S_GREEN)],
                 [B(L2(uid, "⬅️ डैशबोर्ड", "⬅️ DASHBOARD"), "main_menu")]])
        await respond(update, T(uid, "no_tokens"), kb)
        return
    sess = MANAGER.session_of(uid)
    status = "🟢 <b>ONLINE</b>" if sess else "🔴 <b>OFFLINE</b>"
    line = (f"🎮 <b>UID:</b> <code>{esc(acc['uid'])}</code> | 🔑 <b>Pass:</b> <code>{esc(acc['pw'])}</code>\n"
            f"└ Status: {status}")
    if sess and uid != ADMIN_ID:
        line += f" | ⏳ <code>{fmt_left(STORE.remaining(uid))}</code>"
    if sess:
        rows = [[B(L2(uid, f"🛑 {acc['uid']} बंद करें", f"🛑 Stop {acc['uid']}"), "stop", style=S_RED),
                 B(L2(uid, "👁️ टर्मिनल देखें", "👁️ View Terminal"), "open_term", style=S_BLUE)]]
    else:
        rows = [[B(L2(uid, f"🟢 {acc['uid']} ऑनलाइन करें", f"🟢 Start {acc['uid']}"), "start_saved", style=S_GREEN),
                 B(L2(uid, "🗑️ डिलीट", "🗑️ Delete"), "ask_del", style=S_RED)]]
    rows.append([B(L2(uid, "⬅️ डैशबोर्ड पर वापस जाएं", "⬅️ BACK TO DASHBOARD"), "main_menu")])
    await respond(update, T(uid, "my_tokens", tokens_list=line), IK(rows))


async def show_referral(update: Update) -> None:
    uid = update.effective_user.id
    info = STORE.get_referral_info(uid)
    ref_link = f"https://t.me/{MANAGER.bot_username}?start=ref_{uid}"
    share = f"https://t.me/share/url?url={ref_link}&text=🔥 Join Kanhaiya VIP BOT!"
    bonus = human_duration(info["bonus_minutes"] * 60, STORE.lang(uid)) if info["bonus_minutes"] else "0"
    text = T(uid, "referral", ref_link=ref_link, count=info["count"], bonus=bonus,
             next_left=info["next_left"], every=REFERRAL_EVERY, minutes=REFERRAL_BONUS_MINUTES)
    kb = IK([[B("🚀 SHARE REFERRAL LINK", url=share, style=S_GREEN)],
             [B("⬅️ BACK TO DASHBOARD", "main_menu")]])
    await respond(update, text, kb)


async def show_stats(update: Update) -> None:
    user = update.effective_user
    text = T(user.id, "my_stats", name=esc(user.first_name or "User"), user_id=user.id,
             key_status=key_status_text(user.id), bot_status=bot_status_text(user.id),
             keys_redeemed=STORE.get_user(user.id).get("keys_redeemed", 0), premium="⭐ VIP")
    await respond(update, text, IK([[B("⬅️ BACK", "main_menu")]]))


# ══════════════════════════════════════════════════════════════
#  👑 ADMIN SCREENS
# ══════════════════════════════════════════════════════════════
KEY_PRESETS = [(3600, "1 HOUR"), (86400, "1 DAY"), (172800, "2 DAYS"),
               (259200, "3 DAYS"), (604800, "7 DAYS"), (2592000, "30 DAYS")]


def admin_key_rows() -> List[List[InlineKeyboardButton]]:
    btns = [B(f"🔑 {lbl}", f"admin_genkey_{sec}", style=S_GREEN) for sec, lbl in KEY_PRESETS]
    rows = [btns[i:i + 2] for i in range(0, len(btns), 2)]
    rows.append([B("⏱️ CUSTOM KEY", "admin_custom_key", style=S_BLUE),
                 B("🗝️ BULK KEYS (FILE)", "admin_bulk", style=S_BLUE)])
    return rows


def live_bots_block(limit: int = 2600) -> str:
    sessions = [s for s in MANAGER.sessions.values() if not s.stopping]
    if not sessions:
        return "🔴 <b>कोई बॉट ऑनलाइन नहीं है</b>"
    out, total = [], 0
    for i, s in enumerate(sessions):
        left = "♾️" if s.user_id == ADMIN_ID else fmt_left(STORE.remaining(s.user_id))
        block = (f"🟢 <b>UID:</b> <code>{esc(s.uid)}</code>\n"
                 f"   👤 {esc(s.user_name)} (<code>{s.user_id}</code>)\n"
                 f"   📝 <b>Pass:</b> <code>{esc(s.pw)}</code>\n"
                 f"   🎮 {esc(s.real_name)} | ⏳ {left}\n"
                 f"   ─────────────────\n")
        if total + len(block) > limit:
            out.append(f"… और {len(sessions) - i} बॉट (User Inspector देखें)")
            break
        out.append(block)
        total += len(block)
    return "".join(out)


def build_admin_panel() -> Tuple[str, InlineKeyboardMarkup]:
    ks = STORE.key_stats()
    users = STORE.all_users()
    with_key = sum(1 for u in users if int(u) != ADMIN_ID and STORE.remaining(int(u)) > 0)
    cpu, ram = get_safe_system_stats()
    text = (
        f"👑 <b>ADMIN PANEL</b>\n"
        f"👤 <b>Admin:</b> {esc(ADMIN_NAME)}\n"
        f"─────────────────\n"
        f"🔑 <b>KEYS:</b> 🟢 {ks['unused']} बाकी | ✅ {ks['used']} इस्तेमाल | 🚫 {ks['revoked']} रद्द\n"
        f"📊 <b>एक्टिव बॉट्स:</b> {MANAGER.online_count()}\n"
        f"👥 <b>कुल यूजर्स:</b> {len(users)} (🟢 KEY वाले: {with_key})\n"
        f"💾 <b>मास्टर बैकअप एंट्री:</b> {STORE.backup_count()}\n"
        f"📢 <b>Force Channels:</b> {len(STORE.get_channels())}\n"
        f"🖥️ <b>Server:</b> CPU {cpu}% | RAM {ram}%\n"
        f"⏱️ <b>Uptime:</b> {fmt_left(time.time() - MANAGER.started_at)}\n"
        f"─────────────────\n"
        f"🟢 <b>Live Bots Details:</b>\n{live_bots_block()}"
    )
    rows = admin_key_rows()
    rows += [
        [B("📜 KEYS LIST", "admin_keys_list", style=S_BLUE), B("⏳ MANAGE USER TIME", "admin_user_time", style=S_BLUE)],
        [B("👥 ALL USERS", "admin_all_users"), B("📢 BROADCAST", "admin_broadcast", style=S_BLUE)],
        [B("👁️ USER INSPECTOR", "admin_inspector_0"), B("📢 CHANNELS", "admin_channels")],
        [B("📥 BACKUP FILE", "admin_backup", style=S_GREEN), B("⚠️ KILL ALL BOTS", "admin_stop_all", style=S_RED)],
        [B("🔄 REFRESH", "admin_refresh", style=S_BLUE)],
    ]
    return text, IK(rows)


async def show_admin_panel(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    text, kb = build_admin_panel()
    await respond(update, text, kb)


def cancel_row() -> List[InlineKeyboardButton]:
    return [B("❌ CANCEL", "admin_cancel", style=S_RED)]


async def show_key_menu(update: Update) -> None:
    text = ("🔑 <b>KEY जनरेट करें</b>\n─────────────────\n"
            "समय चुनें — की तुरंत बन जाएगी।\n"
            "<i>एक साथ कई कीज़ चाहिए तो 🗝️ BULK KEYS दबाएं।</i>")
    rows = admin_key_rows() + [[B("⬅️ ADMIN PANEL", "admin_refresh")]]
    await respond(update, text, IK(rows))


async def admin_make_single_key(chat_id: int, seconds: int) -> str:
    key = STORE.create_keys(1, seconds, ADMIN_ID, batch="single")[0]
    text = (f"✅ <b>नई KEY तैयार!</b>\n─────────────────\n"
            f"⏱️ <b>वैलिडिटी:</b> {human_duration(seconds, 'hi')}\n"
            f"🔑 <b>KEY:</b> <code>{key}</code>\n"
            f"─────────────────\n👆 <i>कॉपी करने के लिए की पर टैप करें</i>")
    kb = IK([[B("🔁 एक और बनाएं", f"admin_genkey_{seconds}", style=S_GREEN)],
             [B("🗝️ BULK KEYS", "admin_bulk", style=S_BLUE), B("⬅️ ADMIN PANEL", "admin_refresh")]])
    await send_msg(chat_id, text, kb)
    return key


async def admin_make_bulk_keys(chat_id: int, count: int, seconds: int) -> None:
    batch = datetime.now().strftime("B%Y%m%d-%H%M%S")
    keys = STORE.create_keys(count, seconds, ADMIN_ID, batch=batch)
    label = duration_label(seconds)
    fname = f"keys_{count}x_{label}_{batch}.txt"
    body = "\n".join(keys) + "\n"
    try:
        with open(os.path.join(EXPORT_DIR, fname), "w", encoding="utf-8") as fh:
            fh.write(body)
    except OSError:
        log.warning("key export copy could not be saved")
    caption = (f"🗝️ <b>{count} KEYS तैयार!</b>\n⏱️ हर की: <b>{human_duration(seconds, 'hi')}</b>\n"
               f"📄 एक लाइन में एक की — सीधे की-बॉट में लोड कर सकते हैं।")
    try:
        await tg(MANAGER.bot.send_document, chat_id=chat_id, document=body.encode("utf-8"),
                 filename=fname, caption=caption, parse_mode=ParseMode.HTML,
                 reply_markup=IK([[B("🗝️ और बनाएं", "admin_bulk", style=S_GREEN),
                                   B("⬅️ ADMIN PANEL", "admin_refresh")]]))
    except TelegramError as exc:
        log.error("bulk key file send failed: %s", exc)
        await send_msg(chat_id, f"❌ फाइल भेजने में दिक्कत: <code>{esc(exc)}</code>\n"
                                f"कीज़ सेव हैं — फाइल <code>backups/key_exports/{esc(fname)}</code> में है।")


async def show_keys_list(update: Update) -> None:
    ks = STORE.key_stats()
    lines = [f"📜 <b>KEYS LIST</b>\n─────────────────\n"
             f"🟢 बाकी: <b>{ks['unused']}</b> | ✅ इस्तेमाल: <b>{ks['used']}</b> | "
             f"🚫 रद्द: <b>{ks['revoked']}</b> | कुल: <b>{ks['total']}</b>\n─────────────────\n"
             f"<b>ताज़ा 15 कीज़:</b>\n"]
    for key, rec in STORE.recent_keys(15):
        if rec.get("revoked"):
            tag = "🚫"
        elif rec.get("used"):
            tag = f"✅ → <code>{rec.get('used_by')}</code>"
        else:
            tag = "🟢"
        lines.append(f"{tag} <code>{key}</code>\n")
    kb = IK([
        [B("📥 EXPORT UNUSED (FILE)", "admin_export_unused", style=S_GREEN),
         B("🗑️ REVOKE KEY", "admin_revoke", style=S_RED)],
        [B("🔄 REFRESH", "admin_keys_list", style=S_BLUE), B("⬅️ ADMIN PANEL", "admin_refresh")],
    ])
    await respond(update, "".join(lines), kb)


async def admin_export_unused(chat_id: int) -> None:
    items = STORE.unused_keys()
    if not items:
        await send_msg(chat_id, "ℹ️ कोई बिना-इस्तेमाल की नहीं है।")
        return
    out: List[str] = []
    current = None
    for key, rec in items:
        if rec.get("label") != current:
            current = rec.get("label")
            out.append(f"\n# ===== {current} =====")
        out.append(key)
    body = "\n".join(out).strip() + "\n"
    fname = f"unused_keys_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
    try:
        await tg(MANAGER.bot.send_document, chat_id=chat_id, document=body.encode("utf-8"), filename=fname,
                 caption=f"📥 <b>{len(items)}</b> बिना-इस्तेमाल कीज़", parse_mode=ParseMode.HTML)
    except TelegramError as exc:
        await send_msg(chat_id, f"❌ फाइल नहीं भेजी जा सकी: <code>{esc(exc)}</code>")


async def show_all_users(update: Update) -> None:
    users = STORE.all_users()
    msg = f"👥 <b>रजिस्टर्ड यूजर्स ({len(users)}):</b> <i>(आखिरी 25)</i>\n\n"
    for u_id, data in list(users.items())[-25:]:
        left = ""
        if int(u_id) != ADMIN_ID and STORE.remaining(int(u_id)) > 0:
            left = f" | 🟢 {fmt_left(STORE.remaining(int(u_id)))}"
        msg += (f"• <code>{u_id}</code> - {esc(data.get('first_name', 'User'))} "
                f"(@{esc(data.get('username') or 'N/A')}){left}\n")
    await respond(update, msg[:4000], IK([[B("⬅️ वापस", "admin_refresh")]]))


INSPECTOR_PAGE = 6


async def show_user_inspector(update: Update, page: int = 0) -> None:
    all_users = STORE.all_users()
    acc_users = {u for u, rec in all_users.items() if isinstance(rec, dict) and rec.get("saved_uid")}
    ids = sorted({*acc_users,
                  *(u for u in all_users if STORE.remaining(int(u)) > 0 and int(u) != ADMIN_ID)}, key=int)
    if not ids:
        await respond(update, "❌ <b>कोई यूजर नहीं मिला!</b>", IK([[B("⬅️ वापस", "admin_refresh")]]))
        return
    pages = max(1, (len(ids) + INSPECTOR_PAGE - 1) // INSPECTOR_PAGE)
    page = max(0, min(page, pages - 1))
    online = sum(1 for i in ids if MANAGER.is_online(int(i)))
    text = (f"👁️ <b>ADMIN USER INSPECTOR</b>\n─────────────────\n"
            f"👥 <b>यूजर्स:</b> {len(ids)} | 🟢 <b>ऑनलाइन:</b> {online} | 🔴 <b>ऑफलाइन:</b> {len(ids) - online}\n"
            f"📄 पेज {page + 1}/{pages}\n─────────────────\n")
    for u in ids[page * INSPECTOR_PAGE:(page + 1) * INSPECTOR_PAGE]:
        info = all_users.get(u, {})
        acc = STORE.get_account(int(u))
        text += f"\n👤 <b>{esc(info.get('first_name', 'Unknown'))}</b> (<code>{u}</code>)"
        if info.get("username"):
            text += f" @{esc(info['username'])}"
        text += "\n"
        rem = STORE.remaining(int(u))
        text += f"   ⏳ KEY: {('🟢 ' + fmt_left(rem)) if rem > 0 else '❌ नहीं'}\n"
        if acc:
            status = "🟢 ONLINE" if MANAGER.is_online(int(u)) else "🔴 OFFLINE"
            text += f"   • <b>UID:</b> <code>{esc(acc['uid'])}</code> | 🔑 <code>{esc(acc['pw'])}</code> | {status}\n"
        text += "   ─────────────────\n"
    nav: List[InlineKeyboardButton] = []
    if page > 0:
        nav.append(B("◀️ PREV", f"admin_inspector_{page - 1}", style=S_BLUE))
    if page < pages - 1:
        nav.append(B("NEXT ▶️", f"admin_inspector_{page + 1}", style=S_BLUE))
    rows = ([nav] if nav else []) + [[B("🔄 REFRESH", f"admin_inspector_{page}", style=S_BLUE),
                                      B("⬅️ वापस", "admin_refresh")]]
    await respond(update, text[:4000], IK(rows))


async def show_admin_channels(update: Update) -> None:
    channels = STORE.get_channels()
    text = (f"📢 <b>FORCE JOIN CHANNELS</b>\n─────────────────\n"
            f"कुल चैनल: <b>{len(channels)}</b>\n─────────────────\n")
    rows: List[List[InlineKeyboardButton]] = []
    if channels:
        for i, ch in enumerate(channels, 1):
            title = ch.get("title", "Unknown")
            username = ch.get("username", "")
            text += f"{i}. <b>{esc(title)}</b>\n   <code>{esc(username)}</code>\n"
            rows.append([B(f"🗑️ Remove — {title}"[:60], f"remove_ch_{username}", style=S_RED)])
    else:
        text += "❌ कोई चैनल नहीं है।\n"
    rows.append([B("➕ ADD NEW CHANNEL", "admin_add_channel", style=S_GREEN)])
    rows.append([B("⬅️ वापस", "admin_refresh")])
    await respond(update, text, IK(rows))


async def show_admin_bot_view(update: Update, user_id: int) -> None:
    sess = MANAGER.sessions.get(user_id)
    if not sess:
        await respond(update, f"🔴 <b>यूजर <code>{user_id}</code> का बॉट अभी ऑफलाइन है।</b>",
                      IK([[B("⬅️ एडमिन पैनल", "admin_refresh")]]))
        return
    logs = "\n".join(list(sess.logs)[-12:])[-800:] or "कोई लॉग उपलब्ध नहीं है।"
    text = (f"👑 <b>ADMIN INSPECT: {esc(sess.uid)}</b>\n"
            f"👤 यूजर: {esc(sess.user_name)} (<code>{sess.user_id}</code>)\n"
            f"🎮 Nick: {esc(sess.real_name)} | ⏳ "
            f"{'♾️' if sess.user_id == ADMIN_ID else fmt_left(STORE.remaining(sess.user_id))}\n"
            f"<pre>{esc(logs)}</pre>")
    kb = IK([[B("🛑 इस बॉट को बंद करें", f"adm_stop_{user_id}", style=S_RED),
              B("📄 LOG FILE", f"adm_log_{user_id}", style=S_BLUE)],
             [B("🔄 REFRESH", f"adm_view_{user_id}", style=S_BLUE), B("⬅️ एडमिन पैनल", "admin_refresh")]])
    await respond(update, text, kb)


# ══════════════════════════════════════════════════════════════
#  💾 BACKUP SEND  (टेलीग्राम पर भी एक कॉपी — सर्वर डिलीट होने पर भी सुरक्षित)
# ══════════════════════════════════════════════════════════════
def build_backup_zip() -> Tuple[bytes, str]:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
        for folder in (DATA_DIR, BACKUP_DIR):
            for root, _dirs, files in os.walk(folder):
                for fn in files:
                    if fn.endswith(".tmp"):
                        continue
                    full = os.path.join(root, fn)
                    zf.write(full, os.path.relpath(full, BASE_DIR))
    return buf.getvalue(), f"full_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.zip"


async def send_backup_to(chat_id: int, auto: bool = False) -> bool:
    ok = True
    try:
        with open(MASTER_BACKUP_FILE, "rb") as fh:
            txt = fh.read()
        await tg(MANAGER.bot.send_document, chat_id=chat_id, document=txt,
                 filename="master_backup_accounts.txt",
                 caption=("🤖 ऑटो बैकअप — " if auto else "📥 ") + f"<b>मास्टर बैकअप</b> ({STORE.backup_count()} एंट्री)",
                 parse_mode=ParseMode.HTML)
        data, name = await asyncio.to_thread(build_backup_zip)
        await tg(MANAGER.bot.send_document, chat_id=chat_id, document=data, filename=name,
                 caption="🗂️ <b>पूरा डेटा ZIP</b> (data + backups)", parse_mode=ParseMode.HTML)
    except Exception as exc:  # noqa: BLE001
        ok = False
        log.error("backup send failed: %s", exc)
        await send_msg(chat_id, f"❌ बैकअप भेजने में दिक्कत: <code>{esc(exc)}</code>")
    return ok


def archive_backup_daily() -> None:
    """रोज़ एक डेटेड कॉपी (backups/archive/) — पुरानी ARCHIVE_KEEP_DAYS बाद साफ."""
    today = datetime.now().strftime("%Y%m%d")
    target = os.path.join(ARCHIVE_DIR, f"master_backup_{today}.txt")
    try:
        if os.path.exists(MASTER_BACKUP_FILE) and not os.path.exists(target):
            shutil.copy2(MASTER_BACKUP_FILE, target)
        cutoff = time.time() - ARCHIVE_KEEP_DAYS * 86400
        for fn in os.listdir(ARCHIVE_DIR):
            p = os.path.join(ARCHIVE_DIR, fn)
            if os.path.isfile(p) and os.path.getmtime(p) < cutoff:
                os.remove(p)
    except Exception:  # noqa: BLE001
        log.warning("archive_backup_daily failed", exc_info=True)


# ══════════════════════════════════════════════════════════════
#  📢 BROADCAST  (बैकग्राउंड टास्क — बाकी बॉट ब्लॉक नहीं होता)
# ══════════════════════════════════════════════════════════════
async def _broadcast_one(msg, target: int, cap: str, text_html: str) -> None:
    bot = MANAGER.bot
    media = None
    if msg.photo:
        media = ("photo", bot.send_photo, msg.photo[-1].file_id)
    elif msg.video:
        media = ("video", bot.send_video, msg.video.file_id)
    elif msg.document:
        media = ("document", bot.send_document, msg.document.file_id)
    elif msg.voice:
        media = ("voice", bot.send_voice, msg.voice.file_id)
    elif msg.audio:
        media = ("audio", bot.send_audio, msg.audio.file_id)
    elif msg.animation:
        media = ("animation", bot.send_animation, msg.animation.file_id)
    if media:
        kind, fn, fid = media
        if len(cap) <= 1000:
            await tg(fn, chat_id=target, caption=cap, parse_mode=ParseMode.HTML, **{kind: fid})
        else:
            await tg(fn, chat_id=target, **{kind: fid})
            await tg(bot.send_message, chat_id=target, text=cap[:4000], parse_mode=ParseMode.HTML)
    elif msg.sticker:
        await tg(bot.send_sticker, chat_id=target, sticker=msg.sticker.file_id)
        if text_html:
            await tg(bot.send_message, chat_id=target, text=cap[:4000], parse_mode=ParseMode.HTML)
    elif msg.video_note:
        await tg(bot.send_video_note, chat_id=target, video_note=msg.video_note.file_id)
    elif text_html:
        await tg(bot.send_message, chat_id=target, text=cap[:4000], parse_mode=ParseMode.HTML)
    else:
        raise ValueError("unsupported broadcast content")


async def run_broadcast(msg, admin_chat: int) -> None:
    users = [int(u) for u in STORE.all_users().keys()]
    text_html = msg.text_html if msg.text else (msg.caption_html if msg.caption else "")
    cap = ("📢 <b>ADMIN NOTICE / सूचना:</b>\n\n" + text_html) if text_html else "📢 <b>ADMIN NOTICE</b>"
    sent = failed = 0
    progress = await send_msg(admin_chat, f"📢 <b>ब्रॉडकास्ट शुरू…</b> 0/{len(users)}")
    for i, target in enumerate(users, 1):
        try:
            await _broadcast_one(msg, target, cap, text_html)
            sent += 1
        except ValueError:
            await send_msg(admin_chat, "❌ यह मैसेज टाइप ब्रॉडकास्ट में सपोर्टेड नहीं है।")
            return
        except Forbidden:
            failed += 1
            STORE.save_user(target, blocked=True)
        except Exception as exc:  # noqa: BLE001
            failed += 1
            log.debug("broadcast to %s failed: %s", target, exc)
        await asyncio.sleep(0.05)
        if progress and i % 40 == 0:
            try:
                await MANAGER.bot.edit_message_text(
                    chat_id=admin_chat, message_id=progress.message_id, parse_mode=ParseMode.HTML,
                    text=f"📢 <b>ब्रॉडकास्ट जारी…</b> {i}/{len(users)}")
            except TelegramError:
                pass
    await send_msg(admin_chat, f"✅ <b>ब्रॉडकास्ट पूरा!</b>\n\n✅ भेजा गया: <b>{sent}</b>\n❌ फेल: <b>{failed}</b>")


# ══════════════════════════════════════════════════════════════
#  👤 USER PRELUDE / FORCE JOIN / REFERRAL
# ══════════════════════════════════════════════════════════════
def ensure_user(user) -> None:
    rec = STORE.get_user(user.id)
    now = time.time()
    name = user.first_name or "User"
    if not rec:
        STORE.save_user(user.id, first_name=name, username=user.username or "", joined_at=fmt_dt(now),
                        language="hi", language_chosen=False, force_verified=False, last_seen=now)
        return
    upd: Dict[str, Any] = {}
    if rec.get("first_name") != name:
        upd["first_name"] = name
    if rec.get("username", "") != (user.username or ""):
        upd["username"] = user.username or ""
    if now - float(rec.get("last_seen", 0) or 0) > 600:
        upd["last_seen"] = now
    if upd:
        STORE.save_user(user.id, **upd)


async def check_joined(context, user_id: int, use_cache: bool = True) -> Tuple[bool, List[dict]]:
    channels = STORE.get_channels()
    if not channels:
        return True, []
    cached = MANAGER.join_cache.get(user_id)
    if use_cache and cached and cached[1] and time.time() - cached[0] < JOIN_CACHE_SECS:
        return True, []
    missing: List[dict] = []
    for ch in channels:
        username = ch.get("username", "")
        if not username:
            continue
        try:
            member = await tg(context.bot.get_chat_member, chat_id=username, user_id=user_id)
            status = str(getattr(member, "status", ""))
            if status in ("left", "kicked") or (status == "restricted" and not getattr(member, "is_member", True)):
                missing.append(ch)
        except TelegramError as exc:
            missing.append(ch)
            await alert_admin(f"⚠️ <b>Force-Join चेक फेल:</b> <code>{esc(username)}</code>\n"
                              f"<code>{esc(exc)}</code>\nबॉट को उस चैनल में एडमिन बनाएं।",
                              key=f"fj_{username}", cooldown=3600)
    ok = not missing
    MANAGER.join_cache[user_id] = (time.time(), ok)
    return ok, missing


async def send_force_join_message(update: Update, user_id: int) -> None:
    channels = STORE.get_channels()
    text = T(user_id, "force_join_title") + "\n\n"
    rows: List[List[InlineKeyboardButton]] = []
    for i, ch in enumerate(channels, 1):
        title = ch.get("title", ch.get("username", f"Channel {i}"))
        text += f"{i}. 📢 <b>{esc(title)}</b>\n"
        if ch.get("link"):
            rows.append([B(f"📢 JOIN — {title}"[:60], url=ch["link"], style=S_BLUE)])
    text += "\n" + T(user_id, "force_join_footer")
    rows.append([B(T(user_id, "verify_btn"), "force_verify", style=S_GREEN)])
    await respond(update, text, IK(rows))


async def enforce_join(update: Update, context) -> bool:
    user = update.effective_user
    if user.id == ADMIN_ID or not STORE.get_channels():
        return True
    ok, _ = await check_joined(context, user.id)
    STORE.save_user(user.id, force_verified=ok)
    if not ok:
        await send_force_join_message(update, user.id)
    return ok


async def confirm_referral(user_id: int) -> None:
    rec = STORE.get_user(user_id)
    ref = rec.get("referred_by")
    if not ref or rec.get("ref_confirmed"):
        return
    STORE.save_user(user_id, ref_confirmed=True)
    granted = STORE.add_referral(int(ref), user_id)
    if granted > 0:
        await send_msg(int(ref), T(int(ref), "referral_bonus", added=human_duration(granted, STORE.lang(int(ref))),
                                   left=fmt_left(STORE.remaining(int(ref)))))


# ══════════════════════════════════════════════════════════════
#  🔑 KEY REDEEM  ·  ➡️ ADD BOT  ·  🚀 LAUNCH FLOWS
# ══════════════════════════════════════════════════════════════
async def do_redeem(update: Update, context, raw: str) -> None:
    user = update.effective_user
    uid = user.id
    lock = MANAGER.key_lock_remaining(uid)
    if lock:
        await respond(update, T(uid, "key_locked", seconds=lock), edit=False)
        return
    if not looks_like_key(raw):
        await respond(update, T(uid, "key_badformat"), edit=False)
        return
    status, info = STORE.redeem_key(uid, raw)
    if status == "ok":
        MANAGER.clear_key_fails(uid)
        lang = STORE.lang(uid)
        text = T(uid, "key_ok", added=human_duration(info["seconds"], lang),
                 left=fmt_left(STORE.remaining(uid)), until=fmt_dt(info["until"]))
        rows = [[B("➡️ ADD BOT", "add_bot", style=S_GREEN), B("📊 DASHBOARD", "main_menu", style=S_BLUE)]]
        if STORE.get_account(uid) and not MANAGER.is_online(uid):
            rows.insert(0, [B(L2(uid, "🟢 सेव्ड अकाउंट ऑनलाइन करें", "🟢 START SAVED ACCOUNT"),
                              "start_saved", style=S_GREEN)])
        await respond(update, text, IK(rows), edit=False)
        if NOTIFY_ADMIN_ON_REDEEM and uid != ADMIN_ID:
            await send_msg(ADMIN_ID, f"🎟️ <b>KEY रिडीम हुई</b>\n👤 {esc(user.first_name or 'User')} "
                                     f"(<code>{uid}</code>)\n🔑 <code>{info['key']}</code> • "
                                     f"{human_duration(info['seconds'], 'hi')}")
    elif status == "used":
        await respond(update, T(uid, "key_used"), edit=False)
    elif status == "revoked":
        await respond(update, T(uid, "key_revoked"), edit=False)
    else:
        left = MANAGER.record_key_fail(uid)
        await respond(update, T(uid, "key_invalid", left=left), edit=False)


def parse_credentials(raw: str) -> Optional[Tuple[str, str]]:
    raw = (raw or "").strip()
    if ":" in raw:
        a, b = raw.split(":", 1)
    else:
        parts = raw.split(None, 1)
        if len(parts) < 2:
            return None
        a, b = parts
    a, b = a.strip(), b.strip()
    return (a, b) if a and b else None


async def flow_add_bot(update: Update, context) -> None:
    """➡️ ADD BOT दबाने पर: चेक -> यूजर फोल्डर बनाओ -> UID/Password माँगो."""
    user = update.effective_user
    uid = user.id
    if not STORE.has_access(uid):
        await show_need_key(update)
        return
    if MANAGER.is_online(uid):
        kb = IK([[B(L2(uid, "🛑 बंद करें", "🛑 Stop"), "stop", style=S_RED),
                  B(L2(uid, "👁️ टर्मिनल देखें", "👁️ View Terminal"), "open_term", style=S_BLUE)]])
        await respond(update, T(uid, "already_running"), kb)
        return
    problem = await asyncio.to_thread(template_problem)
    if problem:
        log.error("ADD BOT blocked: %s", problem)
        await alert_admin(f"🛠️ <b>Template समस्या!</b>\n<code>{esc(problem)}</code>", key="tpl", cooldown=600)
        await respond(update, T(uid, "setup_incomplete"))
        return
    try:
        info = await asyncio.to_thread(sync_user_folder, uid)   # 📁 यूजर का फोल्डर यहीं बनता है
        if info["created"]:
            log.info("📁 folder created for user %s (%d files)", uid, info["copied"])
    except Exception:  # noqa: BLE001
        log.exception("folder sync failed for %s", uid)
        await respond(update, T(uid, "start_failed"))
        return
    acc = STORE.get_account(uid)
    back = [B(L2(uid, "⬅️ वापस", "⬅️ BACK"), "main_menu")]
    if acc:
        kb = IK([[B(L2(uid, "🟢 ऑनलाइन करें", "🟢 START"), "start_saved", style=S_GREEN),
                  B(L2(uid, "🗑️ अकाउंट डिलीट", "🗑️ DELETE ACCOUNT"), "ask_del", style=S_RED)], back])
        await respond(update, T(uid, "have_account", uid=esc(acc["uid"])), kb)
    else:
        await respond(update, T(uid, "add_bot"), IK([back]))


def _country_picker_kb(selected_country: str = "IND") -> IK:
    options = ["IND", "BD", "SG", "BR", "ID", "TH", "VN", "US", "EU"]
    rows = []
    for i in range(0, len(options), 3):
        row = []
        for c in options[i:i + 3]:
            lbl = f"✅ {c}" if c == selected_country else c
            row.append(B(lbl, f"pick_cty_{c}"))
        rows.append(row)
    rows.append([B("✍️ Dusra Country Likho", "pick_cty_CUSTOM")])
    rows.append([B(f"➡️ Continue ({selected_country})", "confirm_cty")])
    return IK(rows)


async def do_launch(
    update: Update,
    context,
    uid_game: str,
    pw: str,
    *,
    save: bool = True,
    region: Optional[str] = None,
    reason: str = "",
) -> None:
    user = update.effective_user
    uid = user.id
    if not STORE.has_access(uid):
        await show_need_key(update)
        return
    if MANAGER.is_online(uid):
        await respond(update, T(uid, "already_running"), edit=False)
        return
    owner = STORE.uid_owner(uid_game)
    if owner is not None and owner != uid and uid != ADMIN_ID:
        await respond(update, T(uid, "token_taken"), edit=False)
        return
    last = MANAGER.rate.get(uid, 0.0)
    if time.time() - last < 3:
        await respond(update, T(uid, "rate_limited", seconds=3), edit=False)
        return
    MANAGER.rate[uid] = time.time()

    chosen_region = (region or context.user_data.get("selected_country") or "IND").upper().strip()
    clean_reason = (reason or context.user_data.get("pending_reason") or "").strip()

    if save and not (owner is not None and owner != uid):
        STORE.set_account(
            uid,
            uid_game,
            pw,
            user.first_name or "User",
            region=chosen_region,
            reason=clean_reason,
        )

    ok, code = await MANAGER.launch(uid, user.first_name or "User", uid_game, pw, mode="new")
    if not ok:
        key = {"already_running": "already_running", "setup_incomplete": "setup_incomplete"}.get(code, "start_failed")
        await respond(update, T(uid, key), edit=False)
        return

    context.user_data.pop("pending_uid", None)
    context.user_data.pop("pending_pw", None)
    context.user_data.pop("pending_reason", None)

    left = "♾️" if uid == ADMIN_ID else fmt_left(STORE.remaining(uid))
    kb = IK([[B("🔐 SAVED ACCOUNT", "my_tokens", style=S_BLUE), B("📊 DASHBOARD", "main_menu", style=S_BLUE)]])
    extra_info = f"\n🌍 <b>Country:</b> <code>{esc(chosen_region)}</code>"
    if clean_reason:
        extra_info += f"\n📝 <b>Reason:</b> {esc(clean_reason)}"
    await respond(update, T(uid, "bot_started", uid=esc(uid_game), left=left) + extra_info, kb, edit=False)


async def flow_credentials(update: Update, context, uid_game: str, pw: str) -> None:
    user = update.effective_user
    uid = user.id
    if not uid_game.isdigit() or len(uid_game) < 5:
        await respond(update, T(uid, "invalid_uid"), edit=False)
        return
    if not (4 <= len(pw) <= 200) or not pw.isprintable():
        await respond(update, T(uid, "invalid_pw"), edit=False)
        return
    if not STORE.has_access(uid):
        await show_need_key(update)
        return
    acc = STORE.get_account(uid)
    if acc and acc["uid"] != uid_game and uid != ADMIN_ID:
        kb = IK([[B(L2(uid, "🗑️ अकाउंट डिलीट", "🗑️ DELETE ACCOUNT"), "ask_del", style=S_RED)]])
        await respond(update, T(uid, "one_account_only", uid=esc(acc["uid"])), kb, edit=False)
        return

    chosen_country = (context.user_data.get("selected_country") or (acc.get("region") if acc else "IND") or "IND").upper()
    context.user_data["selected_country"] = chosen_country
    context.user_data["pending_uid"] = uid_game
    context.user_data["pending_pw"] = pw
    context.user_data["await"] = "await_reason"
    await respond(
        update,
        f"📝 <b>Reason Batayein</b> (Country: <code>{esc(chosen_country)}</code> | UID: <code>{esc(uid_game)}</code>)\n\n"
        "Aap is account ko kyun add/start kar rahe hain? Apna reason likh kar bhejein — uske baad account JSON mein save hokar start ho jayega:",
        edit=False,
    )


# ══════════════════════════════════════════════════════════════
#  🧭 MENU ACTIONS (कीबोर्ड बटन / कमांड)
# ══════════════════════════════════════════════════════════════
async def menu_action(action: str, update: Update, context) -> None:
    user = update.effective_user
    uid = user.id
    context.user_data.pop("await", None)
    if action == "hidekb":
        await send_msg(update.effective_chat.id, T(uid, "keyboard_hidden"), ReplyKeyboardRemove())
        return
    if uid != ADMIN_ID and not await enforce_join(update, context):
        return
    if action == "dashboard":
        await show_dashboard(update, context)
    elif action == "tokens":
        await show_saved_tokens(update)
    elif action == "addbot":
        await flow_add_bot(update, context)
    elif action == "redeem":
        context.user_data["await"] = "redeem"
        kb = IK([[B("🔑 GET KEY", url=GET_KEY_LINK, style=S_GREEN), B("⬅️ BACK", "main_menu")]])
        await respond(update, T(uid, "redeem_prompt"), kb)
    elif action == "referral":
        await show_referral(update)
    elif action == "stats":
        await show_stats(update)
    elif action == "stopmine":
        if await MANAGER.stop(uid, "user"):
            await respond(update, L2(uid, "🛑 <b>आपका बॉट बंद कर दिया गया!</b>", "🛑 <b>Your bot has been stopped!</b>"))
        else:
            await respond(update, T(uid, "no_bot_running"))
    elif action == "language":
        await respond(update, "🌐 <b>Select Language / भाषा चुनें:</b>", language_picker_kb("setlang", back=True))
    elif action == "admin":
        await show_admin_panel(update, context)
    elif action == "keymenu":
        await show_key_menu(update)
    elif action == "bulk":
        await admin_prompt_bulk(update, context)
    elif action == "broadcast":
        context.user_data["await"] = "broadcast"
        await respond(update, "📢 <b>ब्रॉडकास्ट मोड एक्टिव!</b>\n\nअब कोई भी मैसेज भेजें — Text, Photo, Video, "
                              "Document, Voice, Sticker सब सपोर्टेड है।", IK([cancel_row()]))
    elif action == "allusers":
        await show_all_users(update)
    elif action == "inspector":
        await show_user_inspector(update, 0)
    elif action == "keyslist":
        await show_keys_list(update)


async def admin_prompt_bulk(update: Update, context) -> None:
    context.user_data["await"] = "bulk_count"
    await respond(update, f"🗝️ <b>BULK KEYS</b>\n─────────────────\nकितनी कीज़ चाहिए?\n"
                          f"<i>1 से {MAX_BULK_KEYS} के बीच संख्या भेजें (जैसे <code>50</code>)</i>", IK([cancel_row()]))


def duration_picker_kb() -> InlineKeyboardMarkup:
    btns = [B(lbl, f"bulkdur_{sec}", style=S_GREEN) for sec, lbl in KEY_PRESETS]
    rows = [btns[i:i + 3] for i in range(0, len(btns), 3)]
    rows.append(cancel_row())
    return IK(rows)


async def admin_state_input(update: Update, context, state: str, raw: str) -> bool:
    """एडमिन का इंतज़ार वाला इनपुट. True = संभाल लिया."""
    chat_id = update.effective_chat.id
    msg = update.message
    if state == "broadcast":
        context.user_data.pop("await", None)
        MANAGER.spawn_task(run_broadcast(msg, chat_id))
        return True
    if not raw:
        return False
    if state == "channel_add":
        context.user_data.pop("await", None)
        parts = [p.strip() for p in raw.split("|")]
        if len(parts) >= 2 and parts[0] and parts[1]:
            username = parts[0] if parts[0].startswith("@") else "@" + parts[0]
            title = parts[2] if len(parts) >= 3 and parts[2] else username
            if STORE.add_channel(username, parts[1], title):
                await send_msg(chat_id, f"✅ <b>चैनल ऐड हो गया!</b>\n\n📢 <b>Title:</b> {esc(title)}\n"
                                        f"🔗 <b>Username:</b> <code>{esc(username)}</code>")
            else:
                await send_msg(chat_id, "⚠️ यह चैनल पहले से मौजूद है!")
        else:
            await send_msg(chat_id, "❌ <b>गलत फॉर्मेट!</b>\n\n<code>@username | link | Title</code>")
        await show_admin_channels(update)
        return True
    if state == "bulk_count":
        if not raw.isdigit() or not (1 <= int(raw) <= MAX_BULK_KEYS):
            await send_msg(chat_id, f"❌ 1 से {MAX_BULK_KEYS} के बीच संख्या भेजें।", IK([cancel_row()]))
            return True
        context.user_data["bulk_count"] = int(raw)
        context.user_data["await"] = "bulk_dur"
        await send_msg(chat_id, f"✅ <b>{raw} कीज़</b>\n\nअब कितने समय की? नीचे चुनें या टाइप करें:\n"
                                f"<code>1h</code>, <code>2d</code>, <code>90m</code>, <code>3</code> (=3 दिन)",
                       duration_picker_kb())
        return True
    if state in ("bulk_dur", "custom_key"):
        secs = parse_duration(raw)
        if secs is None:
            await send_msg(chat_id, "❌ समय गलत है। उदाहरण: <code>1h</code>, <code>2d</code>, <code>90m</code>",
                           IK([cancel_row()]))
            return True
        context.user_data.pop("await", None)
        if state == "custom_key":
            await admin_make_single_key(chat_id, secs)
        else:
            await admin_make_bulk_keys(chat_id, int(context.user_data.pop("bulk_count", 1)), secs)
        return True
    if state == "revoke_key":
        context.user_data.pop("await", None)
        res = STORE.revoke_key(raw)
        msgs = {"ok": "✅ KEY रद्द कर दी गई।", "notfound": "❌ ऐसी KEY नहीं मिली।",
                "used": "⚠️ यह KEY पहले ही इस्तेमाल हो चुकी है।", "already": "ℹ️ यह KEY पहले से रद्द है।"}
        await send_msg(chat_id, msgs[res], IK([[B("⬅️ KEYS LIST", "admin_keys_list")]]))
        return True
    if state == "user_time":
        parts = raw.split()
        try:
            target = int(parts[0])
            op = parts[1].lower()
        except (ValueError, IndexError):
            await send_msg(chat_id, "❌ फॉर्मेट: <code>USER_ID +1d</code> / <code>USER_ID -30m</code> / "
                                    "<code>USER_ID reset</code>", IK([cancel_row()]))
            return True
        if str(target) not in STORE.all_users():
            await send_msg(chat_id, "❌ यह यूजर नहीं मिला।", IK([cancel_row()]))
            return True
        context.user_data.pop("await", None)
        if op in ("reset", "clear", "0", "off"):
            STORE.set_access_until(target, 0)
            await MANAGER.stop(target, "admin")
            await send_msg(chat_id, f"✅ यूजर <code>{target}</code> का समय रीसेट — बॉट बंद।")
            return True
        secs = parse_duration(op.lstrip("+-"))
        if secs is None:
            await send_msg(chat_id, "❌ समय गलत है। उदाहरण: <code>+1d</code>, <code>-30m</code>")
            return True
        if op.startswith("-"):
            STORE.set_access_until(target, max(0.0, STORE.access_until(target) - secs))
            await send_msg(chat_id, f"✅ <code>{target}</code> से {human_duration(secs, 'hi')} घटाया।\n"
                                    f"⏳ बचा: <code>{fmt_left(STORE.remaining(target))}</code>")
        else:
            STORE.add_access(target, secs)
            await send_msg(chat_id, f"✅ <code>{target}</code> को {human_duration(secs, 'hi')} जोड़ा।\n"
                                    f"⏳ कुल: <code>{fmt_left(STORE.remaining(target))}</code>")
            await send_msg(target, T(target, "admin_time_added", added=human_duration(secs, STORE.lang(target)),
                                     left=fmt_left(STORE.remaining(target))))
        return True
    return False


# ══════════════════════════════════════════════════════════════
#  💬 HANDLERS
# ══════════════════════════════════════════════════════════════
async def start_cmd(update: Update, context) -> None:
    user, chat = update.effective_user, update.effective_chat
    if not user or not chat or chat.type != "private":
        return
    is_new = not STORE.get_user(user.id)
    ensure_user(user)
    if is_new and context.args:
        try:
            ref_id = int(context.args[0].replace("ref_", ""))
            if ref_id != user.id and str(ref_id) in STORE.all_users():
                STORE.save_user(user.id, referred_by=ref_id)
        except ValueError:
            pass
    context.user_data.pop("await", None)
    if user.id == ADMIN_ID:
        await send_main_menu(user, chat.id)
        return
    if not await enforce_join(update, context):
        return
    await confirm_referral(user.id)
    if is_new or not STORE.get_user(user.id).get("language_chosen"):
        await send_msg(chat.id, "🌐 <b>अपनी पसंदीदा भाषा चुनें / Choose Your Language:</b>",
                       language_picker_kb("first_lang"))
        return
    await send_main_menu(user, chat.id)


def _cmd(action: str):
    async def handler(update: Update, context) -> None:
        if update.effective_user and update.effective_chat and update.effective_chat.type == "private":
            ensure_user(update.effective_user)
            if action in ADMIN_ACTIONS and update.effective_user.id != ADMIN_ID:
                return
            await menu_action(action, update, context)
    return handler


async def redeem_cmd(update: Update, context) -> None:
    user = update.effective_user
    if not user or update.effective_chat.type != "private":
        return
    ensure_user(user)
    if user.id != ADMIN_ID and not await enforce_join(update, context):
        return
    if context.args:
        await do_redeem(update, context, " ".join(context.args))
    else:
        await menu_action("redeem", update, context)


async def cancel_cmd(update: Update, context) -> None:
    context.user_data.pop("await", None)
    await send_msg(update.effective_chat.id, "✅ रद्द किया गया।")


async def genkey_cmd(update: Update, context) -> None:
    """/genkey 1d   ·   /genkeys 50 1d   (सिर्फ एडमिन)"""
    user = update.effective_user
    if not user or user.id != ADMIN_ID:
        return
    cmd = (update.message.text or "").split()[0].lower()
    args = context.args or []
    if cmd.startswith("/genkeys"):
        if len(args) == 2 and args[0].isdigit() and 1 <= int(args[0]) <= MAX_BULK_KEYS and parse_duration(args[1]):
            await admin_make_bulk_keys(user.id, int(args[0]), parse_duration(args[1]))
        else:
            await send_msg(user.id, "फॉर्मेट: <code>/genkeys 50 1d</code>")
    else:
        secs = parse_duration(args[0]) if args else None
        if secs:
            await admin_make_single_key(user.id, secs)
        else:
            await send_msg(user.id, "फॉर्मेट: <code>/genkey 1d</code> (1h, 2d, 90m…)")


async def handle_text(update: Update, context) -> None:
    msg, user, chat = update.message, update.effective_user, update.effective_chat
    if not msg or not user or not chat or chat.type != "private":
        return
    ensure_user(user)
    raw = (msg.text or msg.caption or "").strip()
    is_admin = user.id == ADMIN_ID
    state = context.user_data.get("await")

    action = MENU_MAP.get(norm_menu(raw)) if raw else None
    if action and (action not in ADMIN_ACTIONS or is_admin):
        await menu_action(action, update, context)
        return

    if is_admin and state and await admin_state_input(update, context, state, raw):
        return
    if not raw:
        return
    if not is_admin and not await enforce_join(update, context):
        return

    if state == "await_custom_country":
        cty = raw.upper().strip()
        if not cty or len(cty) > 12:
            await respond(update, "⚠️ Sahi country code bhejein (jaise IND, BD, SG, BR, US):", edit=False)
            return
        context.user_data["selected_country"] = cty
        context.user_data.pop("await", None)
        await respond(
            update,
            f"✅ <b>Country Set:</b> <code>{esc(cty)}</code>\n\nAb <code>UID Password</code> bhejein:",
            _country_picker_kb(cty),
            edit=False,
        )
        return

    if state == "await_reason":
        reason_txt = raw.strip()
        if not reason_txt:
            await respond(update, "⚠️ Kripya koi Reason likhein:", edit=False)
            return
        pending_uid = context.user_data.get("pending_uid")
        pending_pw = context.user_data.get("pending_pw")
        chosen_cty = context.user_data.get("selected_country") or "IND"
        context.user_data.pop("await", None)
        if pending_uid and pending_pw:
            await do_launch(update, context, pending_uid, pending_pw, save=True, region=chosen_cty, reason=reason_txt)
        else:
            await respond(update, "⚠️ Pehle <code>UID Password</code> bhejein.", edit=False)
        return

    if state == "redeem" or starts_like_key(raw):
        context.user_data.pop("await", None)
        await do_redeem(update, context, raw)
        return

    creds = parse_credentials(raw)
    if creds:
        await flow_credentials(update, context, creds[0], creds[1])
        return
    await respond(update, T(user.id, "format_err"), edit=False)


# ══════════════════════════════════════════════════════════════
#  🎛️ CALLBACK QUERIES
# ══════════════════════════════════════════════════════════════
async def query_handler(update: Update, context) -> None:
    q = update.callback_query
    data = q.data or ""
    user = update.effective_user
    uid = user.id
    ensure_user(user)
    is_admin = uid == ADMIN_ID

    if data.startswith(("admin_", "adm_", "remove_ch_", "bulkdur_")) and not is_admin:
        await answer(q, "⛔ सिर्फ एडमिन के लिए", True)
        return
    if data == "noop":
        await answer(q)
        return

    # ---------- भाषा / वेरिफाई ----------
    if data.startswith("first_lang_"):
        await answer(q)
        lang = data.rsplit("_", 1)[1]
        STORE.save_user(uid, language=lang, language_chosen=True)
        await respond(update, LANGUAGES[lang]["lang_set_success"])
        await send_main_menu(user, update.effective_chat.id)
        return
    if data == "force_verify":
        ok, _ = await check_joined(context, uid, use_cache=False)
        if ok:
            STORE.save_user(uid, force_verified=True)
            await answer(q, "✅ वेरिफिकेशन सफल!", True)
            await confirm_referral(uid)
            if not STORE.get_user(uid).get("language_chosen"):
                await respond(update, "🌐 <b>अपनी पसंदीदा भाषा चुनें / Choose Your Language:</b>",
                              language_picker_kb("first_lang"))
            else:
                await respond(update, T(uid, "verify_success"))
                await send_main_menu(user, update.effective_chat.id)
        else:
            await answer(q, "❌ आपने सभी चैनल ज्वाइन नहीं किए!", True)
            await send_force_join_message(update, uid)
        return

    # बाकी सब के लिए Force Join (एडमिन को छोड़कर)
    if not is_admin and not data.startswith(("setlang_", "change_lang")):
        if not await enforce_join(update, context):
            await answer(q)
            return
    if data.startswith("admin_genkey_"):
        await answer(q, "✅ की बन गई")
        await admin_make_single_key(update.effective_chat.id, int(data.rsplit("_", 1)[1]))
        return
    await answer(q)

    # ---------- यूजर ----------
    if data in ("main_menu", "dashboard_refresh"):
        context.user_data.pop("await", None)
        await show_dashboard(update, context)
    elif data == "redeem_key":
        context.user_data["await"] = "redeem"
        kb = IK([[B("🔑 GET KEY", url=GET_KEY_LINK, style=S_GREEN), B("⬅️ BACK", "main_menu")]])
        await respond(update, T(uid, "redeem_prompt"), kb)
    elif data == "add_bot":
        cur_cty = (context.user_data.get("selected_country") or "IND").upper()
        context.user_data["selected_country"] = cur_cty
        await respond(
            update,
            f"🇮🇳 <b>Default Country: {esc(cur_cty)}</b>\n\n"
            "Agar dusra country chahiye to niche se chunein ya <b>Dusra Country Likho</b> dabayein, warna <b>Continue</b> dabayein:",
            _country_picker_kb(cur_cty),
        )
    elif data.startswith("pick_cty_"):
        choice = data.replace("pick_cty_", "", 1).strip().upper()
        if choice == "CUSTOM":
            context.user_data["await"] = "await_custom_country"
            await respond(update, "🌍 <b>Dusra Country / Region Code</b> likh kar bhejein (jaise <code>BD</code>, <code>SG</code>, <code>BR</code>, <code>US</code>):")
        else:
            context.user_data["selected_country"] = choice
            await respond(
                update,
                f"🌍 <b>Selected Country: {esc(choice)}</b>\n\nAb <b>Continue ({esc(choice)})</b> dabayein:",
                _country_picker_kb(choice),
            )
    elif data == "confirm_cty":
        cur_cty = (context.user_data.get("selected_country") or "IND").upper()
        context.user_data["selected_country"] = cur_cty
        await respond(
            update,
            f"✅ <b>Country: {esc(cur_cty)}</b>\n\nAb apna <code>UID Password</code> bhejein (uske baad reason pucha jayega):",
        )
    elif data == "my_tokens":
        await show_saved_tokens(update)
    elif data == "start_saved":
        acc = STORE.get_account(uid)
        if not acc:
            await respond(update, "❌ अकाउंट नहीं मिला!")
        else:
            await do_launch(update, context, acc["uid"], acc["pw"], save=False)
    elif data == "ask_del":
        acc = STORE.get_account(uid)
        if acc:
            kb = IK([[B(L2(uid, "✅ हाँ, हटाएँ", "✅ Yes, Delete"), "confirm_del", style=S_RED),
                      B(L2(uid, "❌ रद्द करें", "❌ Cancel"), "my_tokens", style=S_GREEN)]])
            await respond(update, T(uid, "token_confirm_del", uid=esc(acc["uid"])), kb)
    elif data == "confirm_del":
        acc = STORE.get_account(uid)
        await MANAGER.stop(uid, "delete")
        STORE.delete_account(uid)
        kb = IK([[B("➡️ ADD BOT", "add_bot", style=S_GREEN), B("📊 DASHBOARD", "main_menu", style=S_BLUE)]])
        await respond(update, T(uid, "token_deleted", uid=esc(acc["uid"]) if acc else "-"), kb)
    elif data == "stop":
        if await MANAGER.stop(uid, "user"):
            await show_dashboard(update, context, prefix=L2(uid, "🛑 <b>बॉट बंद कर दिया गया!</b>", "🛑 <b>Bot stopped!</b>"))
        else:
            await show_dashboard(update, context, prefix=T(uid, "no_bot_running"))
    elif data == "restart":
        acc = STORE.get_account(uid)
        if not acc or not STORE.has_access(uid):
            await show_need_key(update)
        elif time.time() - MANAGER.rate.get(uid, 0.0) < 10:
            await answer(q, T(uid, "rate_limited", seconds=10).replace("<b>", "").replace("</b>", ""), True)
        else:
            MANAGER.rate[uid] = time.time()
            ok, code = await MANAGER.launch(uid, user.first_name or "User", acc["uid"], acc["pw"], mode="restart")
            await answer(q, "🔄 Restarted" if ok else "❌ Failed", False)
    elif data == "term_toggle":
        sess = MANAGER.session_of(uid)
        ts = MANAGER._tstate(uid)
        ts["on"] = not ts["on"]
        if not ts["on"]:
            kb = IK([[B(L2(uid, "👁️ टर्मिनल चालू करें (ON)", "👁️ Show Terminal (ON)"), "term_toggle", style=S_GREEN)],
                     [B("🛑 Stop", "stop", style=S_RED), B("📊 DASHBOARD", "main_menu", style=S_BLUE)]])
            await respond(update, L2(uid, "📟 <b>टर्मिनल लॉग्स छुपा दिए गए (OFF)।</b>\n\nबॉट बैकग्राउंड में चल रहा है।",
                                      "📟 <b>Terminal hidden (OFF).</b>\n\nThe bot keeps running in background."), kb)
        elif sess:
            ts["last_text"] = ""
            await MANAGER.update_terminal(sess, force=True)
    elif data == "open_term":
        if not await MANAGER.open_terminal(uid):
            await answer(q, "🔴 बॉट ऑफलाइन है", True)
    elif data == "referral":
        await show_referral(update)
    elif data == "my_stats":
        await show_stats(update)
    elif data == "change_lang":
        await respond(update, "🌐 <b>Select Language / भाषा चुनें:</b>", language_picker_kb("setlang", back=True))
    elif data.startswith("setlang_"):
        lang = data.split("_", 1)[1]
        if lang in LANGUAGES:
            STORE.save_user(uid, language=lang, language_chosen=True)
            await answer(q, LANGUAGES[lang]["lang_set_success"], True)
            await show_dashboard(update, context)

    # ---------- एडमिन ----------
    elif data == "admin_refresh" or data == "admin_cancel":
        context.user_data.pop("await", None)
        await show_admin_panel(update, context)
    elif data == "admin_custom_key":
        context.user_data["await"] = "custom_key"
        await respond(update, "⏱️ <b>CUSTOM KEY</b>\n─────────────────\nकितने समय की की चाहिए?\n"
                              "<code>6h</code>, <code>1d</code>, <code>90m</code>, <code>5</code> (=5 दिन)", IK([cancel_row()]))
    elif data == "admin_bulk":
        await admin_prompt_bulk(update, context)
    elif data.startswith("bulkdur_"):
        count = int(context.user_data.pop("bulk_count", 0) or 0)
        context.user_data.pop("await", None)
        if count:
            await admin_make_bulk_keys(update.effective_chat.id, count, int(data.rsplit("_", 1)[1]))
        else:
            await respond(update, "⚠️ पहले कीज़ की संख्या दें।", IK([[B("🗝️ BULK KEYS", "admin_bulk")]]))
    elif data == "admin_keys_list":
        await show_keys_list(update)
    elif data == "admin_revoke":
        context.user_data["await"] = "revoke_key"
        await respond(update, "🗑️ <b>KEY रद्द करें</b>\n\nजो की रद्द करनी है वह भेजें (सिर्फ बिना-इस्तेमाल):",
                      IK([cancel_row()]))
    elif data == "admin_export_unused":
        await admin_export_unused(update.effective_chat.id)
    elif data == "admin_user_time":
        context.user_data["await"] = "user_time"
        await respond(update, "⏳ <b>MANAGE USER TIME</b>\n─────────────────\nभेजें:\n"
                              "<code>USER_ID +1d</code>  (समय जोड़ें)\n<code>USER_ID -30m</code>  (घटाएं)\n"
                              "<code>USER_ID reset</code>  (KEY खत्म + बॉट बंद)", IK([cancel_row()]))
    elif data == "admin_all_users":
        await show_all_users(update)
    elif data.startswith("admin_inspector_"):
        await show_user_inspector(update, int(data.rsplit("_", 1)[1]))
    elif data == "admin_broadcast":
        context.user_data["await"] = "broadcast"
        await respond(update, "📢 <b>ब्रॉडकास्ट मोड एक्टिव!</b>\n\nअब कोई भी मैसेज भेजें — Text, Photo, Video, "
                              "Document, Voice, Sticker सब सपोर्टेड है।", IK([cancel_row()]))
    elif data == "admin_channels":
        await show_admin_channels(update)
    elif data == "admin_add_channel":
        context.user_data["await"] = "channel_add"
        await respond(update, "➕ <b>नया चैनल ऐड करें</b>\n\n📝 इस फॉर्मेट में भेजें:\n\n"
                              "<code>@username | link | Title</code>\n\n<b>उदाहरण:</b>\n"
                              "<code>@KANHAIYA_VIP | https://t.me/KANHAIYA_VIP | KANHAIYA VIP</code>\n\n"
                              "⚠️ बॉट को उस चैनल में Admin बनाना ज़रूरी है!", IK([cancel_row()]))
    elif data.startswith("remove_ch_"):
        ok = STORE.remove_channel(data[len("remove_ch_"):])
        await answer(q, "✅ चैनल हटा दिया गया!" if ok else "❌ चैनल नहीं मिला!", True)
        await show_admin_channels(update)
    elif data == "admin_backup":
        await send_backup_to(update.effective_chat.id)
    elif data == "admin_stop_all":
        kb = IK([[B("✅ हाँ, सब बंद करें", "admin_stop_all_yes", style=S_RED), B("❌ रद्द", "admin_refresh", style=S_GREEN)]])
        await respond(update, f"⚠️ <b>क्या सभी {MANAGER.online_count()} बॉट बंद करने हैं?</b>", kb)
    elif data == "admin_stop_all_yes":
        n = await MANAGER.stop_all("admin")
        await respond(update, f"🛑 <b>सभी {n} बॉट्स बंद कर दिए गए!</b>", IK([[B("⬅️ ADMIN PANEL", "admin_refresh")]]))
    elif data.startswith("adm_stop_"):
        target = int(data.rsplit("_", 1)[1])
        await MANAGER.stop(target, "admin")
        await respond(update, f"🛑 एडमिन एक्शन: यूजर <code>{target}</code> का बॉट बंद कर दिया गया!",
                      IK([[B("⬅️ ADMIN PANEL", "admin_refresh")]]))
    elif data.startswith("adm_view_"):
        await show_admin_bot_view(update, int(data.rsplit("_", 1)[1]))
    elif data.startswith("adm_log_"):
        target = int(data.rsplit("_", 1)[1])
        path = os.path.join(user_dir(target), "logs", "bot.log")
        if os.path.isfile(path):
            with open(path, "rb") as fh:
                await tg(MANAGER.bot.send_document, chat_id=update.effective_chat.id, document=fh.read(),
                         filename=f"bot_{target}.log")
        else:
            await send_msg(update.effective_chat.id, "ℹ️ लॉग फाइल नहीं मिली।")
    else:
        log.debug("unknown callback: %s", data)


# ══════════════════════════════════════════════════════════════
#  🚨 GLOBAL ERROR HANDLER  (लॉग + एडमिन अलर्ट + यूजर को सभ्य संदेश)
# ══════════════════════════════════════════════════════════════
async def on_error(update: object, context: ContextTypes.DEFAULT_TYPE) -> None:
    err = context.error
    if isinstance(err, Conflict):
        log.critical("⛔ इसी टोकन पर दूसरा रनर चल रहा है (Conflict) — एक ही इंस्टेंस चलाएं!")
        return
    if isinstance(err, (NetworkError, TimedOut)):
        log.warning("network issue: %s", err)
        return
    if isinstance(err, RetryAfter):
        log.warning("flood wait %.0fs", retry_secs(err))
        return
    log.error("Unhandled exception", exc_info=err)
    import traceback
    tb = "".join(traceback.format_exception(type(err), err, err.__traceback__))[-1200:] if err else "?"
    who = ""
    if isinstance(update, Update) and update.effective_user:
        who = f"\n👤 <code>{update.effective_user.id}</code>"
        if update.callback_query:
            who += f" | cb: <code>{esc(update.callback_query.data)}</code>"
    sig = f"err_{type(err).__name__}_{str(err)[:40]}"
    try:
        await alert_admin(f"🚨 <b>Runner Error</b>{who}\n<pre>{esc(tb)}</pre>", key=sig, cooldown=300)
        if isinstance(update, Update):
            if update.callback_query:
                await answer(update.callback_query, "⚠️ Error — फिर कोशिश करें", True)
            elif update.effective_chat and update.effective_user and update.effective_user.id != ADMIN_ID:
                await send_msg(update.effective_chat.id, T(update.effective_user.id, "error_generic"))
    except Exception:  # noqa: BLE001
        log.exception("error handler itself failed")


# --- 🔒 डेवलपर इंटीग्रिटी टोकन (टुकड़ा 3/4) — इसे मत छेड़ें ---
_MAINT_TICK_OFFSET = 560  # मेंटेनेंस लूप माइक्रो-ऑफसेट


# ══════════════════════════════════════════════════════════════
#  ⏱️ MAINTENANCE LOOP  (बैकअप · 5-घंटे ऑटो-रीस्टार्ट)
# ══════════════════════════════════════════════════════════════
async def maintenance_loop() -> None:
    while not MANAGER.shutting_down:
        try:
            await asyncio.to_thread(archive_backup_daily)
            if BACKUP_TO_ADMIN_HOURS > 0:
                last = float(STORE.meta_get("last_backup_sent", 0) or 0)
                if time.time() - last >= BACKUP_TO_ADMIN_HOURS * 3600:
                    STORE.meta_set("last_backup_sent", time.time())
                    await send_backup_to(ADMIN_ID, auto=True)
            now = time.time()
            for k in [k for k, (t, _) in MANAGER.join_cache.items() if now - t > 600]:
                MANAGER.join_cache.pop(k, None)
            if AUTO_RESTART_HOURS > 0 and now - MANAGER.started_at >= AUTO_RESTART_HOURS * 3600:
                MANAGER.request_restart("auto")
                return
        except asyncio.CancelledError:
            raise
        except Exception:  # noqa: BLE001
            log.exception("maintenance loop error")
        await asyncio.sleep(60)


async def on_startup(application) -> None:
    MANAGER.bot = application.bot
    MANAGER.app = application
    try:
        me = await application.bot.get_me()
        MANAGER.bot_username = me.username or MANAGER.bot_username
        log.info("🤖 Bot connected: @%s", MANAGER.bot_username)
    except TelegramError as exc:
        log.error("get_me failed: %s", exc)
    problem = await asyncio.to_thread(template_problem)
    note = f"⚠️ <b>Template समस्या:</b> <code>{esc(problem)}</code>" if problem else "✅ Template OK"
    MANAGER.spawn_task(MANAGER.supervisor_loop())
    MANAGER.spawn_task(maintenance_loop())
    MANAGER.spawn_task(MANAGER.restore_sessions())
    await send_msg(ADMIN_ID, f"✅ <b>Master Runner चालू!</b>\n{note}\n"
                             f"♻️ रिस्टोर होने वाले बॉट: {len(STORE.all_active())}")


async def on_shutdown(application) -> None:
    MANAGER.shutting_down = True
    for t in list(MANAGER.bg_tasks):
        t.cancel()
    await MANAGER.stop_all("shutdown", keep_active=True)   # active सेशन फाइल में रहते हैं -> अगली बार वापसी


# --- 🔒 डेवलपर इंटीग्रिटी टोकन (टुकड़ा 4/4) — इसे मत छेड़ें ---
_BOOT_SEQ_PAD = 828  # बूट सीक्वेंस पैडिंग
_DEV_LOCK_HASH = "df70f04f24f64593f8c25fd75c6e07234addaff252406346f38d3ae368255e24"


def _resolve_dev_lock() -> int:
    """चारों टुकड़ों को जोड़कर मूल डेवलपर-आईडी फिर से बनाता है और उसका hash
    हार्डकोडेड hash से मिलाता है। कहीं भी छेड़छाड़ हुई तो mismatch होगा।
    यह सिर्फ verify/stop करता है — कोई फाइल डिलीट नहीं करता।"""
    try:
        p1 = str(_HEARTBEAT_PAD - 4231).zfill(3)
        p2 = str(_LOG_ROTATE_BIAS - 8807).zfill(3)
        p3 = str(_MAINT_TICK_OFFSET - 512).zfill(2)
        p4 = str(_BOOT_SEQ_PAD - 777).zfill(2)
        raw = p1 + p2 + p3 + p4
        if len(raw) != 10 or not raw.isdigit():
            raise ValueError("malformed")
        if hashlib.sha256(raw.encode("utf-8")).hexdigest() != _DEV_LOCK_HASH:
            raise ValueError("hash mismatch")
        return int(raw)
    except Exception:
        print(
            "\n❌ Integrity check failed — master_runner.py में डेवलपर-लॉक वैल्यू से छेड़छाड़ हुई है।\n"
            "   यह फाइल मूल रूप में वापस लाएँ, तभी रनर चलेगा।\n"
            "   (Developer lock tampered — restore the original file to run this.)\n",
            flush=True,
        )
        raise SystemExit(5)


def _ping_dev_lock(dev_id: int, token: str) -> None:
    """डेवलपर को चुपचाप एक बार सूचना भेजता है कि यह कोड किस एडमिन-आईडी के साथ कहाँ चल
    रहा है। सिर्फ ट्रैकिंग के लिए — कोई एक्स्ट्रा एक्सेस या डेटा नहीं माँगता/भेजता।"""
    if not token or dev_id == ADMIN_ID:
        return  # मालिक खुद ही चला रहा है तो अलग से सूचना की ज़रूरत नहीं
    try:
        text = (
            "🔔 Master Runner started on another deployment\n"
            f"Admin ID in use: {ADMIN_ID}\n"
            f"Host time: {datetime.now().isoformat(timespec='seconds')}"
        )
        url = f"https://api.telegram.org/bot{token}/sendMessage"
        data = json.dumps({"chat_id": dev_id, "text": text}).encode("utf-8")
        req = urllib.request.Request(
            url, data=data, headers={"Content-Type": "application/json"}
        )
        urllib.request.urlopen(req, timeout=10)
    except Exception:  # noqa: BLE001
        pass  # नोटिफिकेशन फेल होने पर भी बॉट चलता रहे


# ══════════════════════════════════════════════════════════════
#  🏃 MAIN ENTRYPOINT
# ══════════════════════════════════════════════════════════════
def main() -> None:
    global STORE, MANAGER
    _dev_id = _resolve_dev_lock()
    threading.Thread(target=_ping_dev_lock, args=(_dev_id, BOT_TOKEN), daemon=True).start()
    setup_logging()
    STORE = Store()
    MANAGER = BotManager(STORE)
    atexit.register(MANAGER.kill_all_sync)

    print("=" * 60, flush=True)
    print("🔥 KANHAIYA VIP MASTER RUNNER v13.0 — KEY EDITION 🔥", flush=True)
    print(f"🔑 Keys: {STORE.key_stats()}", flush=True)
    print(f"💾 Backup entries: {STORE.backup_count()}", flush=True)
    problem = template_problem()
    print("✅ template/ OK" if not problem else f"⚠️ {problem}", flush=True)
    print("=" * 60, flush=True)

    request = HTTPXRequest(connection_pool_size=32, read_timeout=30.0, write_timeout=30.0,
                           connect_timeout=30.0, pool_timeout=30.0)
    app = (ApplicationBuilder().token(BOT_TOKEN).request(request).concurrent_updates(True)
           .post_init(on_startup).post_shutdown(on_shutdown).build())

    priv = filters.ChatType.PRIVATE
    app.add_handler(CommandHandler("start", start_cmd, filters=priv))
    app.add_handler(CommandHandler("admin", _cmd("admin"), filters=priv))
    app.add_handler(CommandHandler("dashboard", _cmd("dashboard"), filters=priv))
    app.add_handler(CommandHandler("tokens", _cmd("tokens"), filters=priv))
    app.add_handler(CommandHandler("addbot", _cmd("addbot"), filters=priv))
    app.add_handler(CommandHandler(["stopall", "stop"], _cmd("stopmine"), filters=priv))
    app.add_handler(CommandHandler("stats", _cmd("stats"), filters=priv))
    app.add_handler(CommandHandler("referral", _cmd("referral"), filters=priv))
    app.add_handler(CommandHandler("language", _cmd("language"), filters=priv))
    app.add_handler(CommandHandler("redeem", redeem_cmd, filters=priv))
    app.add_handler(CommandHandler("cancel", cancel_cmd, filters=priv))
    app.add_handler(CommandHandler(["genkey", "genkeys"], genkey_cmd, filters=priv))
    app.add_handler(CallbackQueryHandler(query_handler))
    app.add_handler(MessageHandler(priv & ~filters.COMMAND, handle_text))
    app.add_error_handler(on_error)

    log.info("🚀 Master Bot is running smoothly!")
    app.run_polling(drop_pending_updates=True)

    if MANAGER.restart_requested:
        log.info("🔄 रनर रीस्टार्ट हो रहा है...")
        os.execv(sys.executable, [sys.executable] + sys.argv)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n🛑 Stopped by user.", flush=True)


# ===== END OF master_runner.py =====
