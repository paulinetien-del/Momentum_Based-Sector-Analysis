"""Refresh data.json with dividend-adjusted month-end closes from Yahoo Finance.

Output format matches the RAW object the page expects:
  {"asOf": "YYYY-MM-DD", "updated": "...", "RAW": {"SPY": [["2024-10-31", 555.81], ...], ...}}
Each ticker gets one point per calendar month (its last trading day), and the
final point is the latest close, i.e. the current month to date.
"""
import datetime as dt
import json
import sys

import yfinance as yf

TICKERS = ["SPY", "XLK", "XLF", "XLV", "XLE", "XLI", "XLY", "XLP", "XLU", "XLB", "XLRE", "XLC"]
START = "2024-10-01"  # keep the same history start as the original snapshot

px = yf.download(TICKERS, start=START, auto_adjust=True, progress=False)["Close"]
px = px[TICKERS].dropna(how="any")  # only days where every ETF has a close
if px.empty:
    sys.exit("No data returned from Yahoo Finance")

# last trading day of each calendar month (the final one is month to date)
month_end = px.groupby([px.index.year, px.index.month]).tail(1)

raw = {
    t: [[d.strftime("%Y-%m-%d"), round(float(v), 4)] for d, v in month_end[t].items()]
    for t in TICKERS
}

out = {
    "asOf": month_end.index[-1].strftime("%Y-%m-%d"),
    "updated": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%MZ"),
    "RAW": raw,
}

with open("data.json", "w") as f:
    json.dump(out, f, separators=(",", ":"))

print(f"data.json updated: {len(month_end)} points per ticker, through {out['asOf']}")
