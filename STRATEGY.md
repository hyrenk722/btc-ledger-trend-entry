# Strategy — BTC Ledger TrendHold

## Idea

Each traded asset (ETH, SOL, RAY) is judged on its own against BTC, using
only the closes the bot has already seen. The bot keeps the full close
history of every asset and, once an asset has at least 97 closes, compares
the latest close with the close from 96 lines earlier — a 24-hour
trailing-return trend filter over 15-minute candles (96 intervals of
15 minutes make one day).

## Rules per asset

- **Entry.** While flat, if the 24-hour trailing return is positive
  (`close_now / close_96_ago − 1 > 0`), buy with 50% of total holdings.
  Half sizing keeps BTC in reserve and caps how much one asset's reversal
  can hurt the equity curve.
- **Exit band.** While holding, if the 24-hour trailing return falls
  below −0.5%, sell 100% of the position. The small negative band avoids
  churning on noise right at zero while still leaving a trend that has
  genuinely rolled over.
- **Trailing stop.** While holding, if the close drops below 95% of the
  price the position actually filled at (the open of the candle after
  the buy was decided), sell 100% regardless of the 24-hour figure. The
  slow trend filter can stay positive during a sharp drop; the 5% stop
  reacts to the position's own loss instead.
- **Late-window entry cutoff.** No new buy is opened once the replay has
  seen more than 272 distinct candle times. A position opened in the
  last stretch of a 288-step window has almost no room to be managed out
  before the forced closing sale, so late entries are skipped entirely;
  exits are never blocked by the cutoff.

Orders are decided on one candle and fill at the next candle's open, so
the bot tracks a pending order per asset and only marks itself as holding
once the fill candle arrives (recording that candle's open as the entry
price). An order whose next candle does not arrive exactly one step later
is treated as rejected and the state is left unchanged.

## Why drawdown control drives the design

The score is final BTC multiplied by one minus the worst drawdown of the
equity curve, so a deep mid-window dip costs score even if the bot later
recovers it. Every choice above is shaped by that: 50% sizing limits the
depth any single position can carve into the curve, the −0.5% exit band
and the 5% trailing stop cut positions before a slide compounds, and the
late-window cutoff avoids fresh exposure when there is no time left to
recover from a bad fill. The bot would rather finish with slightly less
BTC and a shallow drawdown than chase the last move and multiply the
final balance by a much smaller keep factor.

The bot is fully deterministic: no randomness, no clock, no network and
no file access — the same candle stream always produces the same
decisions.
