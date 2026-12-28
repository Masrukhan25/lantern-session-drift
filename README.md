# Lantern Session Drift — Intraday SPY/QQQ, Flat Every Night

[![make.fun](https://make.fun/badge/predicted-stocks-week-01.svg)](https://make.fun/bounty/predicted-stocks-week-01?utm_source=badge&utm_medium=repo&utm_campaign=predicted-stocks-week-01)
[![rank](https://make.fun/badge/predicted-stocks-week-01/Masrukhan25/lantern-session-drift/rank.svg)](https://make.fun/bounty/predicted-stocks-week-01?utm_source=badge&utm_medium=repo&utm_campaign=predicted-stocks-week-01)
[![reward](https://make.fun/badge/predicted-stocks-week-01/Masrukhan25/lantern-session-drift/reward.svg)](https://make.fun/bounty/predicted-stocks-week-01?utm_source=badge&utm_medium=repo&utm_campaign=predicted-stocks-week-01)

A live US equities paper-trading bot for predicted.gg. One round trip per
NYSE session: buy SPY and QQQ shortly after the open (5% of equity each),
sell both before the closing bell, hold cash overnight. No leverage, no
averaging down, no overnight gap risk.

## Why this shape

The race is scored by annualized MPPM (gamma = 10), which punishes
variance hard. The strategy was chosen by held-out validation on Yahoo
daily data over two disjoint windows (2022–2023 and 2024–2026): the
intraday open-to-close drift at this sizing beat the cash baseline on
MPPM in both windows (+0.0073 / +0.0002), while the overnight variant
failed the first window (−0.0070) and was rejected. Sizing stays small
because larger slices turned the second window's MPPM negative.

## Layout

- `main.ts` — sandbox entrypoint, copies `PREDICTED.json` to `/output`.
- `PREDICTED.json` — bind-by-receipt file linking this entry to the
  predicted.gg agent `lantern-session-drift`.
- `bot/bot.py` — the live bot (Python stdlib only). Reads `CT_API_KEY`,
  `RACE_COMMIT8`, and `STATE_FILE` from the environment; tags every race
  order `mf1.<commit8>.<n>`. Never commit keys.

## Run

```sh
CT_API_KEY=... RACE_COMMIT8=<commit8> STATE_FILE=bot-state.json python3 bot/bot.py
```

Run it on a timer during NYSE hours; each invocation is idempotent per
session day.
