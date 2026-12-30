# How fast does a coin's price rise after an Upbit listing notice?

[한국어](README.ko.md)

<!-- answer -->
- **How fast: 10.0% after a tenth of a second, 11.4% after 1 second, 17.6% after 10 seconds, 19.8% after 1 minute.** That is how much more the typical coin (median) costs than just before the notice, if it gets a Korean won market on Upbit, 2025-12-29 to 2026-12-29, on 57, 67, 67 and 84 coins.
- **Bought 10 seconds after the notice, the typical coin was worth 1.8% more an hour later:** 83 of 150 coins stood higher than the price paid, 62 lower.
- **Bought 1 minute after it, nothing was left:** 72 of 150 higher, 72 lower.
<!-- /answer -->

![The typical price from the notice to one minute after it](chart.svg)

Other lists read the peak off a minute candle. This one says where the price stood at a fixed moment, from a tenth of a second after our detector saw the notice. In 2026 it typically saw a listing 13 milliseconds before the coin's price first jumped (45 coins); the clock starts there, not at the time Upbit writes on the notice. Renewed every day.

## The price after each moment

<!-- numbers -->
| After our detector saw the notice | The typical coin, against the last price before it | Coins measured |
|---|---|---|
| 0.1 second | +10.0% | 57 |
| 1 second | +11.4% | 67 |
| 10 seconds | +17.6% | 67 |
| 1 minute | +19.8% | 84 |

Coins that first traded with the notice (12) are not in it: there was no price before to compare with, and most of them stood below their first price an hour later.

Coins that got only Bitcoin or USDT markets (47) moved much less: about 3% after a minute.
<!-- /numbers -->

Many coins stand at 10% or 15% after a tenth of a second because they trade as Binance futures, where an order may not go further than that from a reference price. The first buyers reach the limit within milliseconds.

[Every coin of the last twelve months, and how it was measured](https://ticklisting.com/how-much-do-coins-move-after-upbit-listing/)

## Is it too late to buy after the notice?

Mostly yes, and it is a matter of seconds.

<!-- late -->
Coins that got a Korean won market of their own, 2025-01-21 to 2026-12-29:

| Bought | Typical coin, an hour after the notice | Stood higher | Stood lower | Typical best price in between | Coins |
|---|---|---|---|---|---|
| 1 second after it | +12.8% | 46 | 17 | +21.0% | 66 |
| 10 seconds after it | +1.8% | 83 | 62 | +11.6% | 150 |
| 1 minute after it | no rise | 72 | 72 | +7.6% | 150 |
<!-- /late -->

"Higher" and "lower" are against the price paid. The price before the notice is not in this table, because nobody can still buy at it. The row for one second holds only coins whose notice our own detector saw. [The same table on our site](https://ticklisting.com/answers/is-it-too-late-to-buy-after-a-listing/)

## The 15 latest coins

<!-- listings -->
| Coin | Announced (UTC) | In Seoul | Won market | 0.1 second | 1 second | 10 seconds | 1 minute |
|---|---|---|---|---|---|---|---|
| ICNT | 2026-12-29 04:52:50.033 | 13:52:50 | yes | +15.0% | +15.0% | +22.1% | +36.6% |
| MAGMA | 2026-12-29 04:52:48.387 | 13:52:48 | no | +6.7% | +8.0% | +6.3% | +2.0% |
| FRAX | 2026-12-29 04:52:48.387 | 13:52:48 | no | +4.9% | +5.7% | +3.1% | +5.6% |
| DIA | 2026-12-23 06:50:01.101 | 15:50:01 | yes | +15.0% | +15.1% | +49.2% | +71.5% |
| DNA | 2026-12-23 06:50:01.101 | 15:50:01 | no | not known | not known | not known | +6.5% |
| GEN | 2026-12-23 06:50:01.101 | 15:50:01 | no | not known | not known | not known | +4.5% |
| NOT | 2026-12-17 02:30:05.941 | 11:30:05 | yes | +15.0% | +15.0% | +37.4% | +50.6% |
| COOKIE | 2026-12-17 02:30:05.941 | 11:30:05 | no | +12.9% | +15.0% | +12.8% | +11.5% |
| AEON | 2026-12-17 02:30:05.941 | 11:30:05 | no | not known | not known | not known | +1.4% |
| BANK | 2026-12-15 02:23:23.048 | 11:23:23 | no | +15.0% | +15.0% | +9.9% | +8.9% |
| ZEST | 2026-12-15 02:23:23.048 | 11:23:23 | no | +9.0% | +11.2% | +11.8% | +8.1% |
| BNB | 2026-12-15 02:23:23.048 | 11:23:23 | yes | +0.3% | +0.3% | +0.4% | +0.2% |
| IOTX | 2026-12-09 11:40:01.458 | 20:40:01 | yes | +10.0% | +10.3% | +39.9% | +63.1% |
| JOE | 2026-12-09 07:55:13.369 | 16:55:13 | no | +13.6% | +12.6% | +11.4% | +8.2% |
| VERONA | 2026-12-09 07:55:13.369 | 16:55:13 | no | not known | not known | not known | +11.5% |
<!-- /listings -->

"No rise" means the price was not above the last one before the notice. "Not known" means that nobody recorded single trades at that moment. All the others are in the file below.

## Which notices move the price?

Look for KRW, the Korean won market. "신규 거래지원" is a coin new to Upbit, "디지털 자산 추가" one more market for a coin it already has. One notice can open the won market for one coin and only Bitcoin and USDT markets for the others beside it.
[How to read an Upbit notice](https://ticklisting.com/how-to-read-upbit-listing-notice/)

## The files

[`data/upbit-first-seconds.csv`](data/upbit-first-seconds.csv): two years, one row per coin that had a price before the notice.

| Column | Meaning |
|---|---|
| `post_id` | the notice; a notice with three coins has three rows |
| `coin` | the ticker |
| `won_market` | `yes` = this coin got a market against the Korean won, `no` = Bitcoin or USDT only |
| `announced_at` | when the notice came out, UTC |
| `change_100ms_pct`, `change_1s_pct`, `change_10s_pct`, `change_1m_pct`, `change_5m_pct`, `change_1h_pct` | the price at that moment against the last one before the notice, in %; negative = lower; empty = not known |
| `highest_1h_pct` | the highest price within the hour, in % |
| `page_url` | the page with the chart |

[`data/upbit-listings.csv`](data/upbit-listings.csv): every Upbit listing in the archive with its time, its coins and Upbit's own notice, without prices.

```python
import pandas as pd
d = pd.read_csv("data/upbit-first-seconds.csv")
print(d[d.won_market == "yes"][["change_100ms_pct", "change_1s_pct", "change_10s_pct", "change_1m_pct"]].median())
```

That is the median of all two years; the tables above say which period they count. To renew this copy: `python3 update.py`, no key and no packages needed.

## Known limits

- The first ten seconds come from single trades or one-second candles, most of them on Binance futures. A moment nobody recorded is empty, so the number of coins differs from row to row.
- The minute, and the hour in the second table, come from public trades and candles of one large market per coin.
- A price that somebody traded at is not a price you would have got: a large order pays more.
- Coins are given by ticker. Two coins can share one.
- Upbit is not involved in this list. Past moves promise nothing; this is information, not advice.

Kept by [TickListing](https://ticklisting.com), which detects exchange listings and trades them on your own exchange account. The text was written with AI; the numbers are worked out from public trades.

`data/upbit-listings.csv`, the list of posts: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). `data/upbit-first-seconds.csv` and the figures above: free for your own work and research, not for commercial use. Please name TickListing and link to our site. The prices behind it are public market data of Binance, Bybit, OKX, Coinbase, Upbit and others.
