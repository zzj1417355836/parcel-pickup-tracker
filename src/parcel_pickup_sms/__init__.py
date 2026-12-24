"""Android pickup-SMS component.

Polls an Android phone's SmsForwarder server, parses pickup codes from
service-number SMS, dedupes them, and returns new parcels as plain dicts
that any tracker/UI can consume.
"""
import base64
import hashlib
import hmac
import json
import os
import re
import subprocess
import time
import urllib.parse

__all__ = ["parse_pickup_sms", "PickupSmsClient", "CODE_RE"]

CODE_RE = re.compile(r"(\d{1,3}-\d{1,3}-\d{4})")
KEYWORDS = ("取件", "包裹", "驿站", "已到站")
STATION_RES = (
    re.compile(r"([\u4e00-\u9fff][^，。\s]{1,30}?店)"),
    re.compile(r"(?<!站)到([^，。]{2,40}?店)取件"),
    re.compile(r"【(.{2,40}?(?:驿站|店))】"),
)
CARRIERS = (
    "顺丰", "京东", "中通", "圆通", "申通", "韵达", "极兔", "邮政", "EMS",
    "德邦", "百世", "菜鸟", "丰巢", "拼多多", "淘宝", "天猫",
)


def parse_pickup_sms(content):
    """Parse one SMS body. Returns {code, station, carrier} or None."""
    if not content or not any(k in content for k in KEYWORDS):
        return None
    cm = CODE_RE.search(content)
    if not cm:
        return None
    station = ""
    for rx in STATION_RES:
        sm = rx.search(content)
        if sm:
            station = sm.group(1).strip()
            break
    carrier = next((c for c in CARRIERS if c in content), "")
    return {"code": cm.group(1), "station": station, "carrier": carrier}


class PickupSmsClient:
    """Query + dedupe against a phone-side SmsForwarder server.

    Config via constructor or environment:
      SMS_RELAY_URL, SMS_RELAY_SECRET_FILE, SMS_RELAY_PROXY, SMS_STATE_DIR
    """

    ALERT_AFTER = 20

    def __init__(self, base_url=None, secret_file=None, proxy=None, state_dir=None):
        self.base_url = (base_url or os.environ["SMS_RELAY_URL"]).rstrip("/")
        self.secret_file = secret_file or os.environ["SMS_RELAY_SECRET_FILE"]
        self.proxy = proxy if proxy is not None else os.environ.get("SMS_RELAY_PROXY")
        self.state_dir = state_dir or os.environ.get(
            "SMS_STATE_DIR", os.path.expanduser("~/.local/state/parcel-pickup")
        )
        os.makedirs(self.state_dir, exist_ok=True)

    # -- state helpers -------------------------------------------------
    def _load(self, name, default):
        try:
            with open(os.path.join(self.state_dir, name)) as f:
                return json.load(f)
        except Exception:
            return default

    def _save(self, name, value):
        with open(os.path.join(self.state_dir, name), "w") as f:
            json.dump(value, f)

    # -- phone query ---------------------------------------------------
    def query_sms(self, page_size=30):
        secret = open(self.secret_file).read().strip()
        ts = str(int(time.time() * 1000))
        sign = urllib.parse.quote_plus(
            base64.b64encode(
                hmac.new(secret.encode(), f"{ts}\n{secret}".encode(), hashlib.sha256).digest()
            ).decode()
        )
        body = json.dumps(
            {"timestamp": ts, "sign": sign,
             "data": {"type": "inbox", "page_num": 1, "page_size": page_size}}
        )
        cmd = ["curl", "-sS", "--max-time", "40", "-X", "POST",
               "-H", "Content-Type: application/json",
               "--data", body, f"{self.base_url}/sms/query"]
        if self.proxy:
            cmd[2:2] = ["--proxy", self.proxy]
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
        resp = json.loads(r.stdout)
        assert resp.get("code") == 200, resp.get("msg")
        return resp.get("data") or []

    # -- main entry ----------------------------------------------------
    def poll(self, dry_run=False):
        """Return {seed, new:[...]} or {error, fail_count[, alert]}.

        A failed query means coverage unknown, never "no new parcels".
        First run seeds the dedupe record and reports nothing, so old
        pickup SMS are not imported as new.
        """
        try:
            msgs = self.query_sms()
            if not dry_run:
                self._save("sms-pickup-fail.json", {"count": 0, "alerted": False})
        except Exception as e:
            fail = self._load("sms-pickup-fail.json", {"count": 0, "alerted": False})
            fail["count"] = int(fail.get("count", 0)) + 1
            alert = fail["count"] >= self.ALERT_AFTER and not fail.get("alerted")
            if alert:
                fail["alerted"] = True
            if not dry_run:
                self._save("sms-pickup-fail.json", fail)
            out = {"error": str(e)[:200], "fail_count": fail["count"]}
            if alert:
                out = {"alert": "sms_query_failing", **out}
            return out
        seen_path = os.path.join(self.state_dir, "sms-pickup-seen.json")
        seed = not os.path.exists(seen_path)
        seen = set(self._load("sms-pickup-seen.json", []))
        new_items = []
        for m in msgs:
            parsed = parse_pickup_sms(m.get("content") or "")
            if not parsed:
                continue
            # Dedupe on station + code + SMS date: codes are shelf
            # positions and get reused.
            key = "|".join([
                parsed["station"], parsed["code"],
                str(m.get("date") or hashlib.md5((m.get("content") or "").encode()).hexdigest()[:12]),
            ])
            if key in seen:
                continue
            seen.add(key)
            new_items.append({**parsed, "date_ms": m.get("date"),
                              "content": (m.get("content") or "")[:300]})
        if seed:
            new_items = []
        if not dry_run:
            self._save("sms-pickup-seen.json", sorted(seen))
        return {"seed": seed, "new": new_items}
