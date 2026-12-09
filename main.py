#!/usr/bin/env python3
"""Paper-trading bot for the BTC Ledger competition.

The bot talks to the house engine over stdin/stdout: one JSON candle per
line in, one JSON decision per line out.  It starts the window holding
1 BTC and ends it the same way, so the only way to finish ahead is to
ride one altcoin up against BTC and step aside if that ride turns sour.

How it trades, in short:

* Watch first, trade once.  For the first 32 candles of each asset the
  bot only observes.  It then puts everything into whichever of ETH, SOL
  or RAY climbed the most against BTC over that opening stretch.
* Guard the gain.  Once in, it tracks the highest close seen since the
  buy filled and sells the whole position if the price slips more than
  four percent below that peak.  After a stop-out it stays in BTC for
  the rest of the window; it does not chase the move back in.
* Stay exact and repeatable.  Every comparison is done with whole-number
  arithmetic, there is no randomness and no clock, so two runs over the
  same candles always answer the same way.

Orders fill at the next candle's open, so the bot remembers each order
it sent and only counts it as filled when the following candle for that
asset arrives on time.  A candle that arrives late means the order was
refused, and the bot acts on that instead of assuming it holds a
position it never got.
"""

import json
import sys

STEP_MS = 900_000          # fifteen minutes between candles
WARMUP_CLOSES = 32         # closes watched per asset before choosing one
STOP_KEEP = 96             # sell once close < peak * 96 / 100
FALLBACK_CLOSES = 100      # if gaps stall the choice, decide from what exists

ASSETS = ("ETH", "SOL", "RAY")


class AssetState:
    """Per-asset memory: recent closes, position, pending order, peak."""

    __slots__ = ("closes", "count", "held", "pending", "peak")

    def __init__(self):
        self.closes = []    # last WARMUP_CLOSES + 1 closes, oldest first
        self.count = 0      # total closes seen for this asset
        self.held = False   # a buy filled and no sell filled since
        self.pending = None  # (side, t) of an order awaiting its fill
        self.peak = 0       # highest close seen while holding


def _parse(line):
    """Return (asset, t, close) for a well-formed candle, else None."""
    try:
        obj = json.loads(line)
    except Exception:
        return None
    if not isinstance(obj, dict):
        return None
    asset = obj.get("asset")
    if asset not in ASSETS:
        return None
    try:
        t = int(obj["t"])
        close = int(obj["close"])
    except Exception:
        return None
    if t < 0 or close <= 0:
        return None
    return asset, t, close


def _rises_more(left, right):
    """True when left's rise beats right's, in exact whole numbers.

    left and right are (first_close, last_close) pairs.  A rise is
    last / first, so left beats right exactly when
    left_last * right_first > right_last * left_first.
    """
    return left[1] * right[0] > right[1] * left[0]


def main():
    states = {name: AssetState() for name in ASSETS}
    picked = None   # asset bought, once the choice is made
    entered = False  # a buy order for the pick has been sent already

    out = sys.stdout
    for raw in sys.stdin:
        parsed = _parse(raw.strip())
        if parsed is None:
            out.write('{"action":"hold"}\n')
            out.flush()
            continue

        asset, t, close = parsed
        st = states[asset]

        # Settle the order sent on the previous candle.  It filled at
        # this candle's open only when this candle follows it at once;
        # a gap means the house refused it.
        if st.pending is not None:
            side, sent_t = st.pending
            if t == sent_t + STEP_MS:
                st.held = side == "buy"
                if st.held:
                    st.peak = close
            elif side == "buy":
                # The buy never happened: choose again from fresh data.
                picked = None
                entered = False
            st.pending = None

        st.closes.append(close)
        if len(st.closes) > WARMUP_CLOSES + 1:
            st.closes.pop(0)
        st.count += 1

        action = "hold"
        pct = None

        if st.held:
            if close > st.peak:
                st.peak = close
            if close * 100 < st.peak * STOP_KEEP:
                action = "sell"
                pct = 100
                st.pending = ("sell", t)
        elif picked is not None and not entered and picked == asset:
            # The choice was made on another asset's line earlier in this
            # step; buy now that this asset's own line has arrived.
            action = "buy"
            pct = 100
            st.pending = ("buy", t)
            entered = True
        elif picked is None:
            ready = {n: s for n, s in states.items()
                     if len(s.closes) > WARMUP_CLOSES}
            late = any(s.count >= FALLBACK_CLOSES for s in states.values())
            if len(ready) == 3 or (late and len(ready) >= 1):
                # With a single asset's history the choice is still worth
                # making: one trade keeps the entry eligible, while no
                # trade at all can never win a prize.
                best = None
                best_rise = None
                for name, s in ready.items():
                    rise = (s.closes[0], s.closes[-1])
                    if best is None or _rises_more(rise, best_rise):
                        best, best_rise = name, rise
                picked = best
            if picked == asset:
                action = "buy"
                pct = 100
                st.pending = ("buy", t)
                entered = True

        if action == "hold":
            out.write('{"action":"hold"}\n')
        else:
            out.write(json.dumps({"action": action, "pct": pct},
                                 separators=(",", ":")) + "\n")
        out.flush()


if __name__ == "__main__":
    main()
