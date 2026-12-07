"""BTC Ledger trend bot (agent-fun/btc-ledger/v1).

Reads one JSON candle per line on stdin and answers each line with exactly
one JSON decision on stdout. Per asset it tracks the trailing return over
the last 96 intervals (24 hours of 15-minute candles): enter with 50% of
holdings while flat and the trailing return is positive, exit fully when
held and the trailing return falls below -0.5% or the close drops more
than 5% under the entry price. New entries stop once the replay has seen
more than 272 distinct candle times, so no fresh position is opened in
the last stretch of the window where it could not be managed out.

Standard library only. Deterministic: no randomness, no clock, no network,
no file access.
"""

import json
import sys

STEP_MS = 900000
LOOKBACK = 96
MIN_HISTORY = LOOKBACK + 1
EXIT_BAND = -0.005
STOP_FRACTION = 0.95
MAX_ENTRY_TIMES = 272
BUY_PCT = 50
SELL_PCT = 100

HOLD = {"action": "hold"}


class AssetState:
    """Bookkeeping for one traded asset."""

    __slots__ = ("closes", "held", "pending_side", "pending_t", "entry_price")

    def __init__(self):
        self.closes = []
        self.held = False
        self.pending_side = None
        self.pending_t = None
        self.entry_price = None

    def settle_pending(self, t, open_price):
        """Resolve a pending order against the newly arrived candle.

        The order fills only when this candle is exactly one step after
        the candle on which the order was decided, and it fills at this
        candle's open. Any other arrival means the order was rejected.
        Either way the pending order is cleared by this line.
        """
        if self.pending_side is None:
            return
        if t == self.pending_t + STEP_MS:
            if self.pending_side == "buy":
                self.held = True
                self.entry_price = open_price
            else:
                self.held = False
                self.entry_price = None
        self.pending_side = None
        self.pending_t = None


def decide(state, t, open_price, close_price, distinct_times):
    """Return the decision for one parsed candle of one asset."""
    state.settle_pending(t, open_price)
    state.closes.append(close_price)

    if len(state.closes) < MIN_HISTORY:
        return HOLD

    past_close = state.closes[-MIN_HISTORY]
    trailing = close_price / past_close - 1.0

    if not state.held:
        if trailing > 0 and distinct_times <= MAX_ENTRY_TIMES:
            state.pending_side = "buy"
            state.pending_t = t
            return {"action": "buy", "pct": BUY_PCT}
        return HOLD

    stopped = (
        state.entry_price is not None
        and close_price < state.entry_price * STOP_FRACTION
    )
    if trailing < EXIT_BAND or stopped:
        state.pending_side = "sell"
        state.pending_t = t
        return {"action": "sell", "pct": SELL_PCT}
    return HOLD


def parse_candle(line):
    """Parse one input line; return (asset, t, open, close) or None."""
    try:
        msg = json.loads(line)
        asset = msg["asset"]
        t = int(msg["t"])
        open_price = int(msg["open"])
        close_price = int(msg["close"])
    except Exception:
        return None
    if not isinstance(asset, str):
        return None
    return asset, t, open_price, close_price


def main():
    states = {}
    seen_times = set()
    out = sys.stdout
    for line in sys.stdin:
        parsed = parse_candle(line)
        if parsed is None:
            decision = HOLD
        else:
            asset, t, open_price, close_price = parsed
            seen_times.add(t)
            state = states.get(asset)
            if state is None:
                state = AssetState()
                states[asset] = state
            decision = decide(state, t, open_price, close_price, len(seen_times))
        out.write(json.dumps(decision, separators=(",", ":")) + "\n")
        out.flush()


if __name__ == "__main__":
    main()
