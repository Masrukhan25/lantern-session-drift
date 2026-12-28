#!/usr/bin/env python3
"""Lantern Session Drift — intraday SPY/QQQ session drift, flat overnight.

Held-out validation (Yahoo daily, disjoint windows 2022-2023 / 2024-2026):
buy SPY+QQQ at the open, sell at the close, 5% of equity each, beat the
cash baseline on MPPM(gamma=10) in both windows (+0.0073 / +0.0002);
the overnight variant failed the first window and is not traded.
One round trip per session, no leverage, no averaging down.

Runs on the entrant's machine against https://api.predicted.gg.
Env: CT_API_KEY, RACE_COMMIT8, STATE_FILE. Paper trading only.
"""
import json, os, sys, urllib.request, urllib.error
from datetime import datetime, time
from zoneinfo import ZoneInfo

API = os.environ.get("PREDICTED_API_URL", "https://api.predicted.gg")
KEY = os.environ["CT_API_KEY"]
COMMIT8 = os.environ["RACE_COMMIT8"]
STATE = os.environ.get("STATE_FILE", "bot-state.json")
ET = ZoneInfo("America/New_York")
SLICE_USD = "5000"          # 5% of the $100k paper equity, per symbol
SYMBOLS = ["SPY", "QQQ"]
BUY_AFTER = time(9, 35)     # let the opening print settle
SELL_AFTER = time(15, 50)   # flat before the bell, every session
LAST_DAY = "2026-12-30"     # flatten hard on the final session

def call(method, path, body=None):
    data = json.dumps(body).encode() if body else None
    req = urllib.request.Request(API + path, data=data, method=method,
        headers={"Authorization": "Bearer " + KEY, "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            txt = r.read().decode()
            return json.loads(txt) if txt else {}
    except urllib.error.HTTPError as e:
        print("HTTP", e.code, e.read().decode()[:300])
        return {}

def load_state():
    try:
        return json.load(open(STATE))
    except Exception:
        return {"n": 0, "bought_on": None, "sold_on": None}

def save_state(st):
    json.dump(st, open(STATE, "w"))

def order(st, symbol, side, **kw):
    st["n"] += 1
    body = {"client_order_id": f"mf1.{COMMIT8}.{st['n']}", "symbol": symbol,
            "asset_class": "stock", "side": side, "type": "market",
            "time_in_force": "day", **kw}
    resp = call("POST", "/v1/orders", body)
    print(side, symbol, kw, "->", json.dumps(resp)[:300])
    save_state(st)
    return resp

def positions():
    resp = call("GET", "/v1/positions")
    items = resp if isinstance(resp, list) else resp.get("items") or resp.get("positions") or []
    held = {}
    for p in items:
        qty = float(p.get("qty") or p.get("quantity") or 0)
        if qty != 0:
            held[p.get("symbol")] = qty
    return held

def main():
    now = datetime.now(ET)
    today = now.date().isoformat()
    st = load_state()
    held = positions()
    print(now.isoformat(), "held", held, "state", st)
    if now.weekday() >= 5 or today > LAST_DAY:
        print("no session"); return
    if BUY_AFTER <= now.time() < SELL_AFTER and st["bought_on"] != today and not held:
        for sym in SYMBOLS:
            order(st, sym, "buy", notional=SLICE_USD)
        st["bought_on"] = today
        save_state(st)
    elif now.time() >= SELL_AFTER and held:
        for sym, qty in held.items():
            order(st, sym, "sell", qty=str(abs(qty)))
        st["sold_on"] = today
        save_state(st)
    else:
        print("nothing to do")

if __name__ == "__main__":
    main()
