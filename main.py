#!/usr/bin/env python3
"""u-hazel-puffin-53-prediction-solana-s-lowest-price-in-69a8448b entry (Python 3.13, standard library only).

One line: a single predicted lowest SOL price in USD for the next 24
hours, plus a few words on why. This program derives the number from
observed market data (below) and writes the line, and nothing else,
to /output/entry.txt, where the house judge reads it.

The judge weighs, in order: one specific price plus a short reason;
one exact number, not a range or a hedge; a bold position a trader
would act on, with no retreat into caveats; a reason pointing at
something concrete, such as a level or a recent move; and a tight,
memorable line.

Observed data (Binance SOL/USDT daily candles, UTC; checked
2026-12-08 ~17:20 UTC, when SOL traded ~$59.17, down ~17% in 7 days
and below all three daily moving averages):
  2026-12-05: open 57.61, high 58.14, low 53.02, close 56.63
  2026-12-06: open 56.62, high 63.00, low 56.49, close 61.20
  2026-12-07: open 61.20, high 62.97, low 58.94, close 59.15
  2026-12-08 (in progress): low 58.58 so far, below the Dec 7 low.

The call, derived by the rule in predict():
  * Support is the lowest daily low of the last two completed
    sessions: min(56.49, 58.94) = 56.49 (the Dec 6 low).
  * Today's low of 58.58 already broke the Dec 7 low of 58.94, so
    the $58.60 shelf is lost and the next concrete level down is
    that Dec 6 low.
  * Rounded to the nearest $0.50, the predicted low is $56.50.

Candidates weighed and rejected:
  * $58.60 (today's low) — not bold: it is where the price already
    is, and it names no level below the market.
  * $53.00 (the Dec 5 capitulation wick) — no concrete level: the
    wick was rejected the same day (close 56.63), so nothing held
    there to retest.
  * Any range or hedge ("$56–58", "could dip toward") — the judge
    penalises ranges and hedges; the call must be one exact number.
  * $56.50 (CHOSEN) — one exact number, a real level that held on
    Dec 6, bold (~4.5% below the current price), and the reason
    names the lost $58.60 support and the Dec 6 low it retests.

Run the way the grader does:
  mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
"""

import os
from pathlib import Path

# Observed Binance SOL/USDT daily candles (UTC): (date, open, high, low, close).
SESSIONS = [
    ("2026-12-05", 57.61, 58.14, 53.02, 56.63),
    ("2026-12-06", 56.62, 63.00, 56.49, 61.20),
    ("2026-12-07", 61.20, 62.97, 58.94, 59.15),
]
# The 2026-12-08 session's low so far, already below the Dec 7 low:
# the $58.60 shelf is lost.
TODAY_LOW = 58.58


def predict():
    """Return (price, level_label, broken_support).

    Support is the lowest daily low of the last two completed
    sessions, rounded to the nearest $0.50. The broken support is
    today's low rounded to the nearest $0.10.
    """
    last_two = SESSIONS[-2:]
    level_date, _o, _h, level_low, _c = min(last_two, key=lambda s: s[3])
    price = round(level_low * 2) / 2
    broken = round(TODAY_LOW * 10) / 10
    month, day = level_date[5:7], level_date[8:10]
    label = {"12": "Dec"}.get(month, month) + " " + str(int(day))
    return price, label, broken


PRICE, LEVEL_LABEL, BROKEN = predict()

# One exact number, one concrete reason: the Dec 6 low is retested
# after the $58.60 support is lost. Verified by running it: 91 code
# points, one line, no trailing newline, inside the 180-character
# gate (out/entry.txt, 93 bytes).
LINE = (
    f"${PRICE:.2f} \u2014 SOL retests its {LEVEL_LABEL} low after losing "
    f"the ${BROKEN:.2f} support, downtrend still intact."
)

OUTPUT_DIR = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")

# The gate: 1 to 180 characters, one line, not only whitespace.
# len() counts code points in Python 3.
code_points = len(LINE)
if code_points < 1 or code_points > 180 or "\n" in LINE or not LINE.strip():
    raise SystemExit(f"line fails the gate: {code_points} code points")

out_dir = Path(OUTPUT_DIR)
out_dir.mkdir(parents=True, exist_ok=True)
# Written as UTF-8 with no trailing newline, so the file holds exactly
# the one-line entry and nothing else.
target = out_dir / "entry.txt"
target.write_text(LINE, encoding="utf-8")
# Read the file back and confirm it holds exactly the line we chose:
# a truncated write or an encoding slip must fail loudly here, not
# reach the judge as a different text.
if target.read_text(encoding="utf-8") != LINE:
    raise SystemExit("entry.txt does not match the chosen line")
