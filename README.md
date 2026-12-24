# Gotobi Yen Strategy

![Japan's payday trade](charts/thumbnail.png)

Code, rules, results and trades from my video **This Japanese Payday Trade Worked for 5 Years. Then Came 2025**.

**The short version:** the pattern looks real from 2020 to 2024, on every yen pair I tested and not on two pairs without the yen. Since 2025 it is roughly break-even, and without its best 5 trades it loses money. I don't trade it.

## The idea

*Gotobi* (五十日) are the days of the month divisible by five. Many Japanese companies traditionally settle their bills on them. Importers earn yen but owe dollars, and banks set the day's reference rate at 9:55 AM in Tokyo. Banks can see the demand coming and buy dollars early, so the dollar tends to climb until 9:55.

## The rules

1. **Days:** the 5th, 10th, 15th, 20th, 25th and 30th, only when they fall on a weekday. Weekend dates are skipped, not moved. Japanese holidays are not filtered.
2. **Buy** USD/JPY at 12:00 UTC the calendar day before. For a Monday date, buy at the Sunday reopen.
3. **Sell** at 00:55 UTC, which is 9:55 AM in Tokyo.
4. No stop, no target.

On yen futures (6J) the trade is a **short**, because 6J is quoted in dollars per yen. A trade is skipped if there is no price within 10 minutes of the entry or exit time, or if the futures contract rolls during the trade.

## The results

One 6J contract, about $100,000 of yen, after a $5 fee and 1 tick of slippage per side.

| | 2020 to 2024 | Jan 2025 to Sep 2026 |
|---|---|---|
| Trades | 246 | 85 |
| Winners | 63% | 55% |
| Profit factor | **1.76** | **1.05** |
| Net profit | $17,926 | $500 |
| Worst drawdown | $2,086 | $2,416 |
| Without the best 5 trades | 1.52, +$12,176 | **0.64, -$3,462** |

By year: 2020 +$6,660, 2021 +$3,006, 2022 +$1,891, 2023 +$3,649, 2024 +$2,720, 2025 +$1,479, 2026 -$979.

At micro size (a tenth of the contract, $1 fee, $1.25 tick) costs weigh more: profit factor 1.54 in 2020 to 2024, then 0.91 and a small loss since 2025.

![Average path](charts/1_average_path.png)

## Is it really about the yen?

If companies are really selling yen, the yen should fall against everything, not only the dollar. So I ran the same rules on seven yen pairs, then on two pairs without the yen. Profit factor, fixed $100,000 position:

| Pair | Assumed cost (bp) | 2020 to 2024 | Without best 5 | Jan 2025 to Oct 2026 | Without best 5 |
|---|---|---|---|---|---|
| USD/JPY | 1.0 | 1.78 | 1.56 | 1.15 | 0.75 |
| EUR/JPY | 1.5 | 1.89 | 1.64 | 1.34 | 0.82 |
| GBP/JPY | 2.0 | 1.64 | 1.36 | 1.11 | 0.63 |
| CHF/JPY | 2.0 | 2.00 | 1.75 | 1.23 | 0.83 |
| AUD/JPY | 1.5 | 1.68 | 1.44 | 1.34 | 0.78 |
| CAD/JPY | 2.0 | 1.42 | 1.20 | 1.04 | 0.60 |
| NZD/JPY | 2.5 | 1.54 | 1.31 | 1.20 | 0.69 |
| **No yen:** EUR/USD (buying dollars) | 1.5 | 0.79 | 0.65 | not tested | |
| **No yen:** GBP/USD (buying dollars) | 2.0 | 0.83 | 0.69 | not tested | |

![Yen pairs and control](charts/2_yen_pairs_and_control.png)

![Without the best five trades](charts/3_without_best_5.png)

The yen pairs are built from CME futures on QuantConnect (for example EUR/JPY = 6E ÷ 6J), so the 6J row above and this USD/JPY row differ a little.

## Why I don't trust it

- **It faded.** After 2024 the profit factor went from 1.76 to 1.05, and 2026 lost money. The average move into the fix went from about 9 basis points to about 2.5, which is what other weekdays made before.
- **It leans on five trades.** Since 2025, all seven yen pairs drop below break-even without their best 5.
- **Seven pairs are one bet.** They all share the same yen, so they are not seven separate proofs.
- **The yen was falling anyway.** On other weekdays the dollar gained about 2.5 basis points in the same hours, against about 9 on gotobi days (Tuesday to Friday, before costs). Random sets of other days matched gotobi 1.4% of the time. That points to more than the trend, but it is not proof.
- **The profit is uneven.** In 2020 to 2024 the 20th made $8,779, the 5th lost $866 and the 30th made nothing.
- **2020 to 2024 is not a blind test.** The paper's author had already seen those years.
- **Costs are assumed,** and the trade is held about 13 hours overnight with no stop. The worst trade lost $1,118.
- **85 trades is a small sample.** I can't tell a dead edge from a bad stretch.

![The path since 2025](charts/4_average_path_since_2025.png)

## What else I tried

The rules above are the plain version, and nothing in them was tuned. I also tried to improve them:

| Version | 2020 to 2024 | 2025 to 2026 |
|---|---|---|
| **Plain rule** | 6J: profit factor 1.76 | 6J: 1.05 |
| **Emergency stop:** get out when the trade is down 1% | 6J: 1.56, worse than no stop. It fired 7 times | Not tested |
| **Volatility sizing:** trade smaller when the last 20 days were wilder than usual | USD/JPY: 1.88, against 1.78 without it | **Failed.** USD/JPY: 1.12, and 0.75 without the best 5 trades |
| **Staged stop:** wide at first, tighter from 23:00 UTC | No clear answer: my two data sources disagreed | Not tested |

- **Emergency stop:** it made six of the seven trades worse. On March 10, 2020 it turned a $1,183 winner into a $1,311 loss. The fill is assumed at the next minute's open.
- **Volatility sizing:** I tried nine settings on 2020 to 2024 and kept one: a 20-day window, never larger than normal size.
- **Which version was locked before 2025 to 2026:** the volatility-sized one. The seven-pair numbers for the plain rule came out of that same run, and its 6J result was calculated afterwards. The plain rule was never adjusted, but by then those years were no longer untouched.
- `code/gotobi.py` runs the plain rule only.

## Check it yourself

You need Python 3.10 or newer.

```
pip install -r code/requirements.txt
python code/gotobi.py --trades results/trades_6J.csv --short --size 12500000 --fee 5 --tick 0.0000005
python code/gotobi.py --trades results/trades_6E_control.csv --short --cost 1.5
python code/gotobi.py --trades results/trades_6B_control.csv --short --cost 2
```

That recomputes the results from the trade lists. To run the rules from scratch, bring a 1-minute price file with the columns `time` (UTC) and `open`, plus `contract` for futures. I can't share my price data.

```
python code/gotobi.py USDJPY.csv --cost 1
python code/gotobi.py USDJPY.csv --cost 1 --other-days
python code/gotobi.py 6E.csv --divide 6J.csv --cost 1.5
```

As a cross-check I ran this code on a separate USD/JPY spot file: profit factor 1.67 in 2020 to 2024, 1.03 from 2025 to October 2026.

## What's in the folder

| Path | What it is |
|---|---|
| `code/gotobi.py` | The rules and the backtest |
| `results/trades_6J.csv` | All 331 yen futures trades |
| `results/trades_6E_control.csv`, `trades_6B_control.csv` | The no-yen control trades, 2020 to 2024 |
| `results/yen_pairs.csv` | Results for the seven yen pairs |
| `charts/` | Figures from the video |
| `LICENSE` | MIT |

## Sources

- Oliver Navarro (2026), [A Multi-Strategy Quantitative Portfolio](https://doi.org/10.2139/ssrn.7561158). Where I found the rules.
- Bessho, Sugimoto and Suzuki (2023), [Forex Trading Strategy That Might Be Executed Due to the Popularity of Gotobi Anomaly](https://arxiv.org/abs/2301.13204).

---

Research and education only. Not financial advice. Past results do not predict future results.
