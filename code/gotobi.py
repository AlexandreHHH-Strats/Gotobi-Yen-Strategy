"""Gotobi: buy US dollars against the yen before the 9:55 AM Tokyo fix on "gotobi" days.

Rules
  Days : the 5th, 10th, 15th, 20th, 25th and 30th, only when they fall on a weekday. Weekend dates are skipped, not moved.
  Entry: 12:00 UTC the calendar day before (for Monday dates: the first bar of the Sunday reopen).
  Exit : 00:55 UTC on the day, which is 9:55 AM in Tokyo.
  No stop, no target.

Check the published results, no price data needed:
  python code/gotobi.py --trades results/trades_6J.csv --short --size 12500000 --fee 5 --tick 0.0000005
  python code/gotobi.py --trades results/trades_6E_control.csv --short --cost 1.5

Run it on your own 1-minute file (columns: time in UTC, open, and optionally contract):
  python code/gotobi.py USDJPY.csv --cost 1
  python code/gotobi.py 6J.csv --short --size 12500000 --fee 5 --tick 0.0000005
  python code/gotobi.py 6E.csv --divide 6J.csv --cost 1.5      EUR/JPY built from two futures
  python code/gotobi.py USDJPY.csv --cost 1 --other-days       same hours, every other weekday

--short sells instead of buying. Use it for 6J, 6E and 6B, where buying dollars means selling the contract."""
import argparse
import pandas as pd

DAYS = (5, 10, 15, 20, 25, 30)
LATE = pd.Timedelta("10min")                    # skip if there is no price within 10 minutes of the clock time
HALF_DAY, FIX = pd.Timedelta("12h"), pd.Timedelta("55min")


def load(path):
    d = pd.read_csv(path)
    d.index = pd.DatetimeIndex(pd.to_datetime(d.pop("time"), utc=True)).tz_localize(None)
    d = d[~d.index.duplicated()].sort_index()
    return d[["open"] + (["contract"] if "contract" in d else [])]


def one_trade(d, day):
    """day is the gotobi date. Returns the trade, or the reason there is none."""
    t0, t1 = day - HALF_DAY, day + FIX
    i, j = d.index.searchsorted(t0), d.index.searchsorted(t1)
    if i >= len(d) or j >= len(d):
        return "no price"
    a, z = d.index[i], d.index[j]
    if a >= t1 or (t0.dayofweek != 6 and a - t0 > LATE):
        return "closed at entry"
    if z - t1 > LATE:
        return "closed at exit"
    if "contract" in d and d.contract.iloc[i] != d.contract.iloc[j]:
        return "contract change"
    return dict(date=day, entry_time=a, exit_time=z, entry=d.open.iloc[i], exit=d.open.iloc[j])


def all_trades(d, start, end, other):
    end = min(pd.Timestamp(end), d.index[-1])
    start = max(pd.Timestamp(start), d.index[0])
    out = [one_trade(d, day) for day in pd.date_range(start.normalize(), end, freq="B") if (day.day in DAYS) != other]
    skipped = pd.Series([t for t in out if isinstance(t, str)], dtype=object).value_counts().to_dict()
    return pd.DataFrame([t for t in out if not isinstance(t, str)]), skipped


def profit(T, short, cost, size, fee, tick):
    if size:                                    # futures: whole contracts, fee per round trip, 1 tick lost on each side
        move = (T.entry - T.exit) if short else (T.exit - T.entry)
        return move * size - fee - 2 * tick * size
    ret = T.entry / T.exit - 1 if short else T.exit / T.entry - 1
    return ret * 100_000 - cost * 10            # fixed $100,000 position, cost in basis points


def factor(x):
    loss = -x[x < 0].sum()
    return x[x > 0].sum() / loss if loss else float("nan")


def money(v):
    return f"{'-' if v < 0 else '+'}${abs(v):,.0f}"


def report(label, x):
    if not len(x):
        return
    eq, ex5 = x.cumsum(), x.sort_values().iloc[:-5]
    print(f"{label:<14}{len(x):>5} trades | profit factor {factor(x):.2f} | net {money(x.sum()):>9} | winners {(x > 0).mean():.0%} | worst drawdown ${(eq.cummax().clip(lower=0) - eq).max():,.0f}"
          f" | without the best 5: {factor(ex5):.2f}, {money(ex5.sum())}")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("prices", nargs="?")
    p.add_argument("--trades", help="a trade list instead of prices")
    p.add_argument("--divide", help="second price file: trade prices / divide")
    p.add_argument("--short", action="store_true")
    p.add_argument("--other-days", action="store_true")
    p.add_argument("--start", default="2020-01-02")
    p.add_argument("--end", default="2026-10-30")
    p.add_argument("--cost", type=float, default=1.0, help="round trip, basis points")
    p.add_argument("--size", type=float, help="futures contract size, instead of a $100,000 position")
    p.add_argument("--fee", type=float, default=5.0)
    p.add_argument("--tick", type=float, default=0.0)
    p.add_argument("--out", help="save the trade list")
    a = p.parse_args()
    if bool(a.prices) == bool(a.trades):
        p.error("give one price file, or --trades with a trade list")
    skipped = None
    if a.trades:
        T = pd.read_csv(a.trades, parse_dates=["date"])
        T = T[(T.date >= a.start) & (T.date <= a.end)]
    else:
        T, skipped = all_trades(load(a.prices), a.start, a.end, a.other_days)
        if a.divide:
            U, more = all_trades(load(a.divide), a.start, a.end, a.other_days)
            T = T.merge(U, on="date", suffixes=("", "_b"))
            T["entry"], T["exit"] = T.entry / T.entry_b, T.exit / T.exit_b
            skipped = {"first file": skipped, "second file": more}
    if T.empty:
        raise SystemExit(f"No trades. Skipped: {skipped}")
    T = T.reset_index(drop=True)
    T["net"] = profit(T, a.short, a.cost, a.size, a.fee, a.tick).round(2)
    old = T.date.dt.year <= 2024
    print(f"{a.prices or a.trades}: {T.date.iloc[0]:%Y-%m-%d} to {T.date.iloc[-1]:%Y-%m-%d}" + (f", skipped {skipped}" if skipped is not None else ""))
    report("2020 to 2024", T.net[old])
    report("2025 on", T.net[~old])
    report("Everything", T.net)
    print("By year: " + ", ".join(f"{y} {money(v)}" for y, v in T.net.groupby(T.date.dt.year).sum().items()))
    if a.out:
        T.to_csv(a.out, index=False)


if __name__ == "__main__":
    main()
