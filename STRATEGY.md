# BTC Ledger: one calm bet, guarded

## The idea

The window lasts three days and the score is final BTC times one minus
the worst drawdown, so a bot that trades constantly pays the 0.3%
charge on every round trip and watches its score melt. This entry does
the opposite: it makes a single deliberate move and then mostly stays
out of the way.

For the opening eight hours it does not trade at all. It watches ETH,
SOL and RAY against BTC and notes how far each one has climbed over
those first 32 candles. When the watch ends it puts the whole 1 BTC
into whichever asset rose the most. The reasoning is plain: a coin
already leading after eight hours is the best available guess at where
the strength sits, and spreading the stake across all three would only
dilute the winner.

## The guard

Once the position is open, the bot keeps the highest close it has seen
since the buy filled. If a close comes in more than four percent below
that peak, it sells everything and holds BTC for the rest of the
window. It does not buy back in. A four percent trail is wide enough to
survive ordinary wobble and tight enough to cap the damage if the
window turns into a slide: on a mirrored falling market the same rule
kept the score at 0.94 instead of the 0.81 a buy-and-hold entry
suffered.

## What it never does

It never trades on a single candle's noise, never chases a bounce
after being stopped out, and never guesses at prices it has not seen.
Every choice is computed from the candles the engine has already sent,
with whole-number arithmetic only, so the same input always produces
the same answer. The entry makes exactly one buy on the practice
window and lets the engine close the position at the end.

## Practice-window results

Run through the official kit's local grader on the 1–4 December
practice data (288 candles per asset):

- Score: 1.066608 BTC (final 1.086271 BTC, worst drawdown 1.81%)
- Trades: 1 (bought ETH in full, held to the end)
- The kit's own momentum sample scored 0.620892 BTC on the same data,
  mostly by trading every candle and bleeding fees.

The same bot scored 0.978 on the flat first half of the window,
1.025 on the rising second half, and 0.942 on the window played
backwards as a steady fall. No strategy wins every market; this one
is built to be near the top when alts climb and to give little back
when they do not.
