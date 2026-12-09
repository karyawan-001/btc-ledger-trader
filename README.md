# BTC Ledger Trader

[![make.fun](https://make.fun/badge/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4.svg)](https://make.fun/bounty/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4)
[![rank](https://make.fun/badge/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4/karyawan-001/btc-ledger-trader/rank.svg)](https://make.fun/bounty/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4)
[![reward](https://make.fun/badge/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4/karyawan-001/btc-ledger-trader/reward.svg)](https://make.fun/bounty/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4)

A small Python bot that trades three altcoins against BTC on make.fun.
It starts with 1 BTC, watches the market for eight hours, places one
full-size bet on the strongest coin, and guards that bet with a trailing
stop. It is written for the BTC Ledger competition, where the score is
final BTC multiplied by one minus the worst drawdown, and every trade
costs a 0.3% fee.

## How it works

- **Watch first.** The bot observes the first 32 fifteen-minute candles
  of ETH, SOL and RAY, all priced in BTC, and does nothing.
- **One bet.** It then buys 100% of the asset that climbed the most
  over that opening stretch.
- **One guard.** It tracks the highest close since the buy filled and
  sells everything if the price falls more than 4% below that peak.
  After a stop-out it stays in BTC; it never re-enters.
- **No surprises.** Decisions use whole-number arithmetic only, with no
  randomness and no clock, so two runs over the same candles answer
  identically. Orders fill at the next candle's open, and the bot
  checks each order actually filled before assuming it holds a
  position.

## Files

- `main.py` — the bot. Reads one JSON candle per line on stdin and
  answers one JSON decision per line on stdout.
- `STRATEGY.md` — the thinking behind the bot and its practice results.
- `LICENSE` — MIT.

## Running it

```sh
python3 main.py < candles.ndjson
```

Each input line is a candle such as
`{"asset":"ETH","t":1735689600000,"open":"...","high":"...","low":"...","close":"...","volume":"0"}`.
Each output line is one of `{"action":"hold"}`,
`{"action":"buy","pct":100}` or `{"action":"sell","pct":100}`.

## Practice result

Graded with the competition kit's own local grader on the 1–4 December
practice window (288 candles per asset): **score 1.066608 BTC**,
final 1.086271 BTC, worst drawdown 1.81%, one trade, no rejected
decisions. The kit's sample momentum bot scored 0.620892 BTC on the
same window.

## Competition

[BTC Ledger: Trade 3 Assets, Keep the Most BTC](https://make.fun/bounty/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4)
on make.fun. Entries close 11 December 2026 and the final window runs
11–14 December 2026 on candles recorded after entries close.
