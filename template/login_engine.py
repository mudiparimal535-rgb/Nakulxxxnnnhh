# ═══════════════════════════════════════════════════════════════
#   BRYAN CODEX — Login Engine (Free Fire OB55 guest login)
#   MajorLogin payload + GetLoginData, used by sessions.py
# ═══════════════════════════════════════════════════════════════
import asyncio
import json
import os
import random
import time
import uuid
from datetime import datetime

import httpx
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad
from google_play_scraper import app as play_scraper
from protobuf_decoder.protobuf_decoder import Parser

from Pb2 import MajoRLoGinrEs_pb2, PorTs_pb2, MajoRLoGinrEq_pb2

import time as _time

C = {"reset": "\033[0m", "cyan": "\033[1;36m", "green": "\033[1;32m", "yellow": "\033[1;33m",
     "red": "\033[1;31m", "magenta": "\033[1;35m", "white": "\033[1;37m", "gray": "\033[1;90m",
     "blue": "\033[1;34m", "orange": "\033[38;5;208m", "gold": "\033[38;5;220m"}


def c(text, color):
    return f"{C.get(color, '')}{text}{C['reset']}"


def log(level, msg):
    icons = {"INFO": ("cyan", "ℹ"), "OK": ("green", "✔"), "WAIT": ("yellow", "◌"),
             "WARN": ("orange", "⚠"), "ERROR": ("red", "✘"), "BOT": ("magenta", "★"),
             "NET": ("blue", "⇄")}
    color, icon = icons.get(level, ("white", "•"))
    print(f" {c('[' + _time.strftime('%H:%M:%S') + ']', 'gray')} {c(f'{icon} {level:<5}', color)} {c('│', 'gray')} {msg}")


def print_box(title, lines):
    if lines and isinstance(lines[0], tuple):
        lines = [f"{c(k, 'white')} {c('›', 'gray')} {c(v, 'green')}" for k, v in lines]
    width = 56
    print()
    print(c(f"┌{'─' * width}┐", "magenta"))
    print(c("│", "magenta") + c(f"  {title.center(width - 4)}  ", "gold") + c("│", "magenta"))
    print(c(f"├{'─' * width}┤", "magenta"))
    for line in lines:
        print(c("│", "magenta") + f"  {line}")
    print(c(f"└{'─' * width}┘", "magenta"))
    print()


# Regions the game server refuses for this client (add e.g. "IND" here if it gets blocked again)
BLOCKED_REGIONS = set()

AES_KEY = b'Yg&tc%DEuh6%Zc^8'
AES_IV  = b'6oyZDr22E3ychjM%'

BADGE_VALUES = {
    "s1": 1048576,
    "s2": 32768,
    "s3": 2048,
    "s4": 64,
    "s5": 262144,
}

REGION_LANG = {
    "BD": "bn", "IND": "hi", "PK": "ur", "SG": "en", "ID": "id",
    "ME": "ar", "VN": "vi", "TW": "zh", "CIS": "ru", "TH": "th",
    "EU": "en", "US": "en", "SAC": "es", "LK": "en", "BR": "pt",
}

DEFAULT_HEADERS = {
    'User-Agent': 'UnityPlayer/2018.4.12f1 (UnityWebRequest/1.0, libcurl/8.5.0-DEV)',
    'Connection': 'Keep-Alive',
    'Accept-Encoding': 'gzip',
    'Content-Type': 'application/x-www-form-urlencoded',
    'Expect': '100-continue',
    'X-Unity-Version': '2018.4.12f1',
    'X-GA-SV': '1789535859',
    'X-GA': 'v1 1',
    'ReleaseVersion': 'OB55',
}



# ═══════════════════════════════════════════════════════════════
#              ★ Protobuf Helpers ★
# ═══════════════════════════════════════════════════════════════

def _pb_varint(n):
    if n < 0:
        n = (1 << 64) + n
    out = bytearray()
    while True:
        b = n & 0x7F
        n >>= 7
        if n:
            b |= 0x80
        out.append(b)
        if not n:
            break
    return bytes(out)


def _pb_tag(f, w):
    return _pb_varint((f << 3) | w)


def _pb_field(f, v):
    if isinstance(v, bool):
        v = int(v)
    if isinstance(v, int):
        return _pb_tag(f, 0) + _pb_varint(v)
    if isinstance(v, str):
        d = v.encode('utf-8')
        return _pb_tag(f, 2) + _pb_varint(len(d)) + d
    if isinstance(v, (bytes, bytearray)):
        d = bytes(v)
        return _pb_tag(f, 2) + _pb_varint(len(d)) + d
    return b""


def get_proto_field(d, key, default=None):
    if not d or not isinstance(d, dict):
        return default
    if key in d:
        return d[key].get('data', default)
    if str(key) in d:
        return d[str(key)].get('data', default)
    return default


async def parse_results(parsed_results):
    result_dict = {}
    for result in parsed_results:
        field_data = {"wire_type": result.wire_type}
        if result.wire_type in ("varint", "string", "bytes"):
            field_data["data"] = result.data
        elif result.wire_type == "length_delimited":
            if hasattr(result.data, "results"):
                field_data["data"] = await parse_results(result.data.results)
            elif isinstance(result.data, list):
                field_data["data"] = await parse_results(result.data)
            else:
                field_data["data"] = str(result.data)
        result_dict[str(result.field)] = field_data
    return result_dict




# ═══════════════════════════════════════════════════════════════
#              ★ AES Helpers ★
# ═══════════════════════════════════════════════════════════════

async def aes_encrypt(payload, key, iv):
    cipher = AES.new(key, AES.MODE_CBC, iv)
    return cipher.encrypt(pad(payload, AES.block_size))


async def encrypt_packet(packet_hex, key, iv):
    cipher = AES.new(key, AES.MODE_CBC, iv)
    packet_bytes = bytes.fromhex(packet_hex)
    padded_packet = pad(packet_bytes, AES.block_size)
    return cipher.encrypt(padded_packet).hex()



# ═══════════════════════════════════════════════════════════════
#              ★ LOGIN ENGINE ★
# ═══════════════════════════════════════════════════════════════

async def get_playstore_version():
    loop = asyncio.get_event_loop()
    try:
        res = await loop.run_in_executor(
            None,
            lambda: play_scraper('com.dts.freefireth', lang='hi', country='id'),
        )
        return res.get("version", "1.132.8")
    except Exception:
        return "1.132.8"


async def version_config(client_http, region="IND"):
    app_version = await get_playstore_version()
    lang = REGION_LANG.get(region, "hi")
    api_url = (
        f"https://version.ggwhitehawk.com/live/ver.php?version={app_version}"
        f"&lang={lang}&device=android&channel=android&appstore=googleplay"
        f"&region={region}&whitelist_version=1.3.0&whitelist_sp_version=1.0.0"
    )
    try:
        res = await client_http.get(api_url)
        data = res.json()
        return (
            data.get("latest_release_version"),
            data.get("remote_version"),
            data.get("server_url"),
        )
    except Exception:
        return None


async def get_access_token(client_http, uid, password):
    url = "https://100067.connect.garena.com/oauth/guest/token/grant"
    hdrs = {
        "Host": "100067.connect.garena.com",
        "User-Agent": "Dalvik/2.1.0 (Linux; U; Android 12; SM-G998B Build/SP1A.210812.016)",
        "Content-Type": "application/x-www-form-urlencoded",
        "Accept-Encoding": "gzip, deflate, br",
        "Connection": "close",
    }
    data = {
        "uid": str(uid),
        "password": str(password),
        "response_type": "token",
        "client_type": "2",
        "client_secret": "2ee44819e9b4598845141067b281621874d0d5d7af9d8f7e00c1e54715b7d1e3",
        "client_id": "100067",
    }
    for attempt in range(3):
        try:
            r = await client_http.post(url, headers=hdrs, data=data)
            if r.status_code == 200:
                rd = r.json()
                return rd.get("open_id"), rd.get("access_token"), rd.get("platform", 4)
        except Exception:
            pass
        await asyncio.sleep(0.5)
    return None


def _client_info(open_id, access_token, platform="4", extra=None, region="IND", client_version=None):
    """Same client profile as the working Emote_API.py (_client_info)."""
    platform = str(platform)
    d = {3: datetime.now().strftime("%Y-%m-%d %H:%M:%S"), 4: "free fire", 5: 1, 7: client_version or "2.133.11",
         8: "Android OS 10 / API-29 (QP1A.190711.020/1617006012)", 9: "Handheld", 10: "Vi India", 11: "WIFI",
         12: 1600, 13: 720, 14: "320", 15: "ARM64 FP ASIMD AES | 2301 | 8", 16: 2799,
         17: "PowerVR Rogue GE8320", 18: "OpenGL ES 3.2 build 1.11@5425693",
         19: "Google|9f7d6b8b-b10c-454a-852d-06332cd498eb", 20: "151.158.158.220", 21: "en",
         22: open_id, 23: platform, 24: "Handheld", 25: "realme RMX2189", 26: str(region).upper(),
         29: access_token, 30: 1, 41: "Vi India", 42: "WIFI", 57: "1ac4b80ecf0478a44203bf8fac6120f5",
         60: 19799, 61: 2536, 62: 5056, 64: 2768, 65: 19999, 66: 2536, 67: 19799, 73: 1,
         74: "/data/app/com.dts.freefiremax-ShI7E0dK8p1IiZ785pvuVQ==/lib/arm64", 76: 2,
         77: "38f4751a330688ab124c2c804cec90a5|/data/app/com.dts.freefiremax-ShI7E0dK8p1IiZ785pvuVQ==/base.apk",
         78: 2, 79: 2, 81: "64", 83: "2019118527", 86: "OpenGLES3", 87: 3071, 88: 4, 92: 67920,
         93: "android_max",
         94: "KqsHT+UrR1HKqb6+1db+Ofei+NtZr2+hbiBo3yKDL8w+8E3S5qF2IgEEe1fFQFyHRzl4iyHjHp+QsfeLbjJ6+DidTiKxm0ak2uYYa6QR4nAUdlZR",
         95: 111107, 96: '{"cur_rate":null,"support_etc2":true}', 97: 1, 98: 1, 99: platform, 100: platform,
         102: "", 104: 83812, 105: 1,
         106: "https://dl-bs.ggpolarbear.com/live/ABHotUpdates/|https://core-bs.ggpolarbear.com/live/ABHotUpdates/|a4332cb1c1a84e51dd77441e4856ed5a",
         107: "1.9393e7b8e53e8aeb"}
    d.update(extra or {})
    out = bytearray()
    for k, v in d.items():
        out += _pb_field(k, v)
    return bytes(out)


async def build_majorlogin_payload(open_id, access_token, platform, client_version, for_getlogin=False, region="IND"):
    try:
        if for_getlogin:
            raw = _client_info(open_id, access_token, platform,
                               {20: "27.59.76.15", 90: "New Delhi", 91: "DL", 99: "0"},
                               region=region, client_version=client_version)
        else:
            raw = _client_info(open_id, access_token, platform, region=region, client_version=client_version)
        return await aes_encrypt(raw, AES_KEY, AES_IV)
    except Exception as e:
        log("ERROR", f"Payload build error : {e}")
        return None


async def send_majorlogin(client_http, data, release_version, server_url):
    try:
        url = f"{server_url}MajorLogin" if server_url.endswith('/') else f"{server_url}/MajorLogin"
        req_headers = DEFAULT_HEADERS.copy()
        req_headers["ReleaseVersion"] = str(release_version)

        response = await client_http.post(url, headers=req_headers, data=data)
        if response.status_code != 200 or len(response.content) < 40:
            return None

        res_proto = MajoRLoGinrEs_pb2.MajorLoginRes()
        try:
            res_proto.ParseFromString(response.content)
        except Exception:
            pass

        if not (res_proto.account_uid and res_proto.token):
            for offset in range(min(128, len(response.content))):
                try:
                    cc = MajoRLoGinrEs_pb2.MajorLoginRes()
                    cc.ParseFromString(response.content[offset:])
                    if cc.account_uid and cc.token:
                        res_proto = cc
                        break
                except Exception:
                    pass

        parsed = Parser().parse(response.content.hex())
        dict_res = await parse_results(parsed)

        key_val = get_proto_field(dict_res, 22) or res_proto.key or AES_KEY
        iv_val  = get_proto_field(dict_res, 23) or res_proto.iv  or AES_IV

        if isinstance(key_val, str):
            try: key_val = bytes.fromhex(key_val)
            except Exception: pass
        if isinstance(iv_val, str):
            try: iv_val = bytes.fromhex(iv_val)
            except Exception: pass

        res_proto.key = key_val
        res_proto.iv  = iv_val
        if not res_proto.url:
            res_proto.url = server_url
        return res_proto
    except Exception as e:
        log("ERROR", f"MajorLogin error : {e}")
        return None


async def send_getlogin(client_http, data, base_url, token, release_version):
    try:
        url = f"{base_url.rstrip('/')}/GetLoginData"
        req_headers = DEFAULT_HEADERS.copy()
        req_headers["ReleaseVersion"] = str(release_version)
        req_headers["Authorization"] = f"Bearer {token}"
        req_headers["X-GA-SV"] = str(int(time.time()))
        req_headers.pop("Expect", None)
        req_headers["Accept"] = "*/*"

        response = await client_http.post(url, headers=req_headers, content=data)
        if response.status_code != 200:
            body = response.content[:120].decode("utf-8", "ignore").replace("\n", " ")
            log("ERROR", f"GetLoginData HTTP {response.status_code} @ {url} | {body}")
            return None

        raw = response.content
        if raw[:2] == b"\x1f\x8b":
            try:
                import gzip
                raw = gzip.decompress(raw)
            except Exception:
                pass

        # try: plain protobuf, then AES-decrypted, then AES-decrypted after a 64 byte header
        candidates = [raw]
        for chunk in (raw, raw[64:]):
            if chunk and len(chunk) % 16 == 0:
                try:
                    candidates.append(AES.new(AES_KEY, AES.MODE_CBC, AES_IV).decrypt(chunk))
                except Exception:
                    pass
        if len(raw) > 64:
            candidates.append(raw[64:])

        for buf in candidates:
            if not buf:
                continue
            res_proto = PorTs_pb2.GetLoginData()
            try:
                res_proto.ParseFromString(buf)
            except Exception:
                try:
                    from Crypto.Util.Padding import unpad
                    res_proto.ParseFromString(unpad(buf, 16))
                except Exception:
                    continue
            if not res_proto.Online_IP_Port:
                continue
            try:
                parsed = Parser().parse(buf.hex())
                dict_res = await parse_results(parsed)
            except Exception:
                dict_res = {}
            return res_proto, dict_res

        log("ERROR", f"GetLoginData: reply has no online server ({len(raw)} bytes, {raw[:32].hex()})")
        return None
    except Exception as e:
        log("ERROR", f"GetLoginData error : {e}")
        return None


async def do_login(uid, password, region_pref="IND"):
    async with httpx.AsyncClient(verify=False, timeout=15.0) as client_http:
        log("NET", "Fetching version configuration ...")
        vc = await version_config(client_http, region_pref)
        if not vc:
            log("ERROR", "Version config failed.")
            return None
        release_version, client_version, server_url = vc
        log("OK", f"Version : {client_version} │ Release : {release_version}")

        log("NET", "Fetching access token ...")
        tg = await get_access_token(client_http, uid, password)
        if not tg:
            log("ERROR", "Wrong UID or password — access token not received.")
            return None
        open_id, access_token, platform = tg
        log("OK", "Access token received successfully.")

        log("INFO", "Building MajorLogin payload ...")
        payload = await build_majorlogin_payload(open_id, access_token, platform, client_version, region=region_pref)
        if not payload:
            log("ERROR", "Payload build failed.")
            return None

        log("NET", "Sending MajorLogin request ...")
        major_res = await send_majorlogin(client_http, payload, release_version, server_url)
        if not major_res or not major_res.account_uid:
            log("ERROR", "MajorLogin was rejected by the server.")
            return None
        log("OK", f"Account UID accepted : {major_res.account_uid}")

        log("NET", "Sending GetLoginData request ...")
        gl_payload = await build_majorlogin_payload(open_id, access_token, platform, client_version, for_getlogin=True, region=region_pref)
        gl = None
        tried = []
        for host in (major_res.url, "https://client.ind.freefiremobile.com", "https://clientbp.ppmainecoonghj.com"):
            if not host or host.rstrip("/") in tried:
                continue
            tried.append(host.rstrip("/"))
            gl = await send_getlogin(client_http, gl_payload, host, major_res.token, release_version)
            if gl:
                major_res.url = host
                break
        if not gl:
            log("ERROR", "GetLoginData failed.")
            return None
        res_proto, dict_res = gl
        log("OK", "Login data received successfully.")

        online_addr = res_proto.Online_IP_Port or get_proto_field(dict_res, 14, "0.0.0.0:0")
        if ':' in online_addr:
            online_ip, online_port = online_addr.split(":")
        else:
            online_ip, online_port = "0.0.0.0", "0"

        chat_addr = res_proto.AccountIP_Port or get_proto_field(dict_res, 32, online_addr)
        if ':' in chat_addr:
            chat_ip, chat_port = chat_addr.split(":")
        else:
            chat_ip, chat_port = online_ip, online_port

        print_box("BRYAN CODEX — LOGIN SUCCESS", [
            ("Bot UID",     major_res.account_uid),
            ("Account Name", res_proto.AccountName or "Unknown"),
            ("Region",      major_res.region or region_pref),
            ("Clan ID",     res_proto.Clan_ID or 0),
            ("Online",      f"{online_ip}:{online_port}"),
            ("Chat",        f"{chat_ip}:{chat_port}"),
            ("Server",      major_res.url),
        ])

        return {
            "bot_uid":      str(major_res.account_uid),
            "token":        major_res.token,
            "region":       major_res.region or region_pref,
            "key":          major_res.key or AES_KEY,
            "iv":           major_res.iv or AES_IV,
            "timestamp":    major_res.timestamp or int(time.time()),
            "online_ip":    online_ip,
            "online_port":  online_port,
            "chat_ip":      chat_ip,
            "chat_port":    chat_port,
            "account_name": res_proto.AccountName or "Unknown",
            "clan_id":      res_proto.Clan_ID or 0,
            "clan_data":    res_proto.Clan_Compiled_Data or "",
            "server_url":   major_res.url,
        }

