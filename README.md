# BTC Ledger — TrendHold

A deterministic trading bot for the make.fun competition
[BTC Ledger: Trade 14 Assets, Keep the Most BTC](https://make.fun/bounty/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4).

[![make.fun · u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4](https://make.fun/badge/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4.svg)](https://make.fun/bounty/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4)
[![rank](https://make.fun/badge/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4/hyrenk722/btc-ledger-trend-entry/rank.svg)](https://make.fun/bounty/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4/leaderboard)
[![reward](https://make.fun/badge/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4/hyrenk722/btc-ledger-trend-entry/reward.svg)](https://make.fun/bounty/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4)

## Strategy

The score is final BTC multiplied by one minus the worst drawdown, so the
bot is built drawdown-first. Per asset (ETH, SOL, RAY against BTC) it tracks
the trailing 24-hour return over 15-minute candles: it enters with 50% of
holdings while flat and that return is positive, and exits fully when the
return falls below −0.5% or the close drops 5% under the entry price. No new
positions are opened in the last stretch of the window. Full description in
[STRATEGY.md](STRATEGY.md).

## Run

The bot speaks the `agent-fun/btc-ledger/v1` line protocol: one JSON candle
per stdin line, one JSON decision per stdout line.

```
python3 main.py
```

Python 3.13, standard library only. Deterministic: no randomness, no clock,
no network, no file access.
