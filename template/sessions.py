"""Multi-server + account rotation.

* Every region has its own Session (own queue/lock).
* A region can have several accounts. They run one after another, each for
  `rotate_hours` (default 6). The next account logs in ~60s BEFORE the current
  one is stopped, so the bot never goes offline during a hand-off.
* Every account run gets a fresh, isolated copy of bot_core.py (own globals).
* Single-account regions are simply re-logged-in every `rotate_hours`
  (old session is stopped first, because the same account can't be online twice).
"""
import asyncio
import importlib.util
import json
import os
import time

import login_engine

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ACCOUNTS_FILE = os.path.join(BASE_DIR, "accounts.json")
HANDOFF_OVERLAP = 60            # seconds the next account logs in before the switch
MIN_STAY = 60                   # safety floor so a bad config can never loop-login
MAX_TOKEN_LIFETIME_H = 6.5      # never run one login longer than this (token ~7h)


def _log(region, msg):
    print(f"\033[1;90m[{time.strftime('%H:%M:%S')}]\033[0m \033[1;35m[{region}]\033[0m {msg}")


def _load_bot_core_copy(tag):
    """Load bot_core.py as a brand-new module so it has its own globals."""
    spec = importlib.util.spec_from_file_location(f"bot_core_{tag}", os.path.join(BASE_DIR, "bot_core.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class Running:
    """One logged-in account: its bot_core copy + its TCP tasks."""

    def __init__(self, uid, core, tasks):
        self.uid = uid
        self.core = core
        self.tasks = tasks

    def crashed(self):
        return any(t.done() for t in self.tasks)

    async def stop(self):
        c = self.core
        for t in list(getattr(c, "spm_tasks", {}).values()):
            t.cancel()
        for t in self.tasks:
            t.cancel()
        await asyncio.gather(*self.tasks, return_exceptions=True)
        for w in (getattr(c, "online_writer", None), getattr(c, "whisper_writer", None)):
            try:
                if w:
                    w.close()
            except Exception:
                pass
        c.online_writer = None
        c.whisper_writer = None


class Session:
    def __init__(self, region, accounts, rotate_hours):
        self.region = region.upper()
        self.accounts = accounts                     # [(uid, password), ...]
        self.rotate_seconds = min(float(rotate_hours), MAX_TOKEN_LIFETIME_H) * 3600
        self.core = None                             # active bot_core copy
        self.running = None
        self.current_uid = None
        self.switch_at = None                        # epoch seconds of next rotation
        self.lock = asyncio.Lock()                   # one account = one squad at a time
        self.waiting = 0

    def ready(self):
        c = self.core
        return bool(c and c.online_writer and not c.online_writer.is_closing()
                    and c.whisper_writer and not c.whisper_writer.is_closing()
                    and c.control_key and c.control_iv and c.region)

    async def _start_account(self, uid, password):
        """Login + connect. Returns a Running, or raises."""
        result = await login_engine.do_login(uid, password, self.region)
        if not result:
            raise RuntimeError("login failed")
        core = _load_bot_core_copy(f"{self.region}_{uid}_{int(time.time())}")
        core.bot_uid = result["bot_uid"]
        core.ToKen = result["token"]
        core.region = result["region"]
        core.control_key = result["key"]
        core.control_iv = result["iv"]
        key, iv, ts = result["key"], result["iv"], int(result["timestamp"])
        _log(self.region, f"login OK | uid {result['bot_uid']} | name {result['account_name']}")

        chat_auth = core.create_auth_token_chat(int(result["bot_uid"]), result["token"], ts, key, iv)
        online_auth, _ = core.build_ob55_online_auth(int(result["bot_uid"]), result["token"], ts, key, iv)

        ready = asyncio.Event()
        t1 = asyncio.create_task(core.TcPChaT(result["chat_ip"], result["chat_port"],
                                              chat_auth, key, iv, result, ready, result["region"]))
        run = Running(uid, core, [t1])
        try:
            await asyncio.wait_for(ready.wait(), timeout=60)
            await asyncio.sleep(1)
            run.tasks.append(asyncio.create_task(
                core.TcPOnLine(result["online_ip"], result["online_port"], key, iv, online_auth)))
            await asyncio.sleep(2)
        except Exception:
            await run.stop()
            raise
        return run

    async def run_forever(self):
        n = len(self.accounts)
        idx = 0
        fails = 0
        while True:
            uid, pw = self.accounts[idx]
            old = self.running

            if n == 1 and old:                       # same account can't be online twice
                async with self.lock:
                    await old.stop()
                    self.running, self.core = None, None
                old = None

            try:
                _log(self.region, f"starting account {idx + 1}/{n} (uid {uid})")
                new = await self._start_account(uid, pw)
            except asyncio.CancelledError:
                raise
            except Exception as e:
                fails += 1
                _log(self.region, f"account {uid} failed: {e}")
                if self.region in getattr(login_engine, "BLOCKED_REGIONS", set()):
                    _log(self.region, "region is blocked by Garena for this client -> this server is "
                                      "turned OFF. Set enabled=false for it in accounts.json.")
                    return
                if n > 1:
                    idx = (idx + 1) % n              # try the next account in the pool
                await asyncio.sleep(min(10 * 2 ** min(fails - 1, 5), 300))
                continue
            fails = 0

            # hand-off: swap the active session (waits for any emote in progress)
            async with self.lock:
                self.running, self.core, self.current_uid = new, new.core, uid
                self.switch_at = time.time() + self.rotate_seconds
            if old:
                await old.stop()
                _log(self.region, f"previous account {old.uid} stopped")
            _log(self.region, f"ACTIVE: uid {uid} | next switch in {self.rotate_seconds / 3600:.1f}h")

            # stay on this account until rotation time (or a crash)
            wait = max(MIN_STAY, self.rotate_seconds - (HANDOFF_OVERLAP if n > 1 else 0))
            t0 = time.monotonic()
            while time.monotonic() - t0 < wait:
                await asyncio.sleep(5)
                if new.crashed():
                    _log(self.region, f"account {uid} connection died -> switching/restarting")
                    break
            idx = (idx + 1) % n


# ---------------- registry ----------------
SESSIONS = {}          # region -> Session
DEFAULT_REGION = None


def load_sessions():
    global DEFAULT_REGION
    with open(ACCOUNTS_FILE, "r", encoding="utf-8") as f:
        cfg = json.load(f)
    rh = cfg.get("rotate_hours", {"IND": 6, "default": 6.5})
    if not isinstance(rh, dict):
        rh = {"default": rh}

    pool = {}
    for acc in cfg.get("accounts", []):
        region = str(acc.get("region", "")).upper().strip()
        uid, pw = str(acc.get("uid", "")).strip(), str(acc.get("password", "")).strip()
        if not acc.get("enabled", True) or not region:
            continue
        if not uid.isdigit() or not pw or pw.startswith("PUT_"):
            print(f"[accounts] skipping {region} entry: uid/password not filled in")
            continue
        pool.setdefault(region, []).append((uid, pw))

    for region, accounts in pool.items():
        hours = rh.get(region, rh.get("default", 6.5))
        SESSIONS[region] = Session(region, accounts, hours)
        mode = "rotation" if len(accounts) > 1 else "token refresh"
        print(f"[accounts] {region}: {len(accounts)} account(s), {mode} every {hours}h")

    if not SESSIONS:
        raise SystemExit("No enabled accounts in accounts.json")
    pref = str(cfg.get("default_region", "")).upper()
    DEFAULT_REGION = pref if pref in SESSIONS else next(iter(SESSIONS))
    return SESSIONS


def get_session(region=None):
    return SESSIONS.get((region or DEFAULT_REGION or "").upper())
