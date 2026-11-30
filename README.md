# Meteora Pool Efficiency

Quite a small Python pipeline that pulls in Meteora pool data from the GeckoTerminal API,
ranks pools by their capital efficiency (24h volume divided by liquidity) and tracks
how the ratio changes from day to day.

## How it works

- `fetch.py` requests up to 60 pools (3 pages) from the API, saves them to
  `meteora_data.json` and copies a timestamped snapshot into `history/`, though I initially started by requesting 20 pools (1 page) from the API.
- `main.py` reads the data, drops pools below a minimum liquidity, and prints a
  ranked table.
- `trend.py` reads every snapshot in `history/` and compares each pool's
  efficiency over time, matching pools by address.
- `history.py` holds the snapshot-copy function used by `fetch.py`.- `analysis.py` uses pandas to group pools by size and compare their
  efficiency. It saves `band_medians.png`.
- `plot_trends.py` draws efficiency over time for five pools and saves
  `efficiency_over_time.png`.
- `plot_pool.py` splits one pool's ratio into volume and liquidity and saves
  `pool_breakdown.png`.
- `.github/workflows/daily-fetch.yml` it is a GitHub Actions workflow. It runs
  `fetch.py` every day at 12:00 UTC (1pm in Nigeria) and saves the new snapshot
  into `history/`.

At first, I ran the `fetch.py` from my laptop with Windows Task Scheduler. It missed
a day when I had no power or bad network, and the snapshots came at all sorts of
times. I've moved it to GitHub, so collecting the data doesn't depend on my
laptop anymore.

## Run it

    pip install requests pandas matplotlib pytest
    python fetch.py
    python main.py
    python trend.py
    python analysis.py
    python plot_trends.py
    python plot_pool.py
    pytest

`trend.py` needs at least two snapshots that contain the same pool, so run
`fetch.py` on separate days before expecting output.

## The metric

Volume / liquidity shows how much trading a pool handles for each dollar of
capital in it. A high value suggests more fee potential for liquidity providers.
It is not profit: it ignores fee rates, impermanent loss and rewards.

## Choices I made

- **Minimum liquidity of \$100,000.** Small pools with a spike in volume kept climbing the rankings.
  I tested both \$50,000 and \$100,000 and stuck with the higher amount.
  A single cutoff number doesn't tell the whole story.
- **Matching pools by address.** Several pairs show up more than once with different results, so the name
  can't be trusted to identify the pool correctly.

## Data

Data comes from the GeckoTerminal API (DEX id `meteora`). I have not confirmed
that every pool returned is a DLMM pool, so I describe them as Meteora pools.
An early version ran on handwritten sample data. My first live attempt
failed because I called the GeckoTerminal website instead of the API.
`fetch.py` waits up to like 30 seconds for each page and tries again up to three
times if the connection gets timed out. I added that after getting a read timeout.
Snapshot filenames use UTC. The ones my laptop made before that are named in
Nigerian time, which is an hour ahead.

## What I found

### Findings from 10th November 2026

- 25 of 60 pools passed the \$100,000 filter. MUSK / USDC ranked first at 15.43x
  with about \$106,800 of liquidity, just above the cutoff.
- The largest pools had low ratios. ANTFUN / USDT has about \$14.7M of liquidity
  and a 0.09x ratio.
- The same pair can be very different pools. One HYPE / SOL pool shows 10.74x
  and another 0.62x. I don't yet know why.
- This is one snapshot, so it shows no trend yet.


### Pool size and efficiency, 14th November 2026
- Efficiency dropped as pools got bigger. Under \$100k the median was 18.09x,
  and above \$500k it was under 1x. A few pools under \$100k are extreme, so the
  mean (115.24x) is far above the median there. That's part of why I use a
  \$100,000 cutoff. The two biggest bands have just 5 and 3 pools, so they're too
  small to trust. 
- I wondered why the mean for pools under \$100k was 115x when the median was
  only 18x. Five pools were behind it: each had under \$600 of liquidity but
  \$178k to \$450k of daily volume, which gives ratios between 308x and 780x.
  They're all well below my \$100,000 cutoff, so they never show up in the
  ranking. I don't know yet why they trade so much on so little liquidity.


![Median efficiency by pool size](band_medians.png)
- One snapshot from 14 November 2026. n is the number of pools in each band.


### Efficiency over time, 9 to 16 November 2026

![Efficiency by day](efficiency_over_time.png)

One reading per day for the five pools I have readings for on the most days.

- STONK / SOL fell from about 4.5x to about 1.2x on the first day, then
  went down to about 0.6x.
- HYPE / SOL (6oQ9...6MK8) was the highest line on most days and peaked near
  17.7x on 15 November.
- WBTC / SOL started near 16x, then settled between about 7x and 10x.
- SPCX / SOL jumped to about 12.8x on 12 November and fell back the next day.
  That's a single day, so I'm not reading much into it.
- 
### What's behind STONK / SOL's fall, 9 to 29 November 2026

![STONK / SOL breakdown](pool_breakdown.png)

The ratio is volume divided by liquidity, so it can drop because volume falls or
because liquidity grows. I wanted to know which one it was for STONK / SOL, so I
plotted both next to the ratio.

| Measure | 9 Nov | 29 Nov | Change |
|---|---|---|---|
| 24h volume | \$9.43M | \$0.48M | -94.9% |
| Liquidity | \$2.11M | \$0.87M | -58.8% |
| Volume / liquidity | 4.48x | 0.56x | -87.6% |

Mostly it was volume. It dropped by almost 95%, with big falls on the first day
(\$9.43M to \$2.89M) and on 22 November. Liquidity fell as well, but in a different
way: it slid to about \$1.64M by 22 and 23 November, then halved in a single day
to \$0.82M on 24 November. Less liquidity pushes the ratio up, so that cushioned
the fall. If liquidity had stayed at \$2.11M, the ratio on 29 November would have
been about 0.23x instead of 0.56x.

The ratio also bounced to 1.06x on 24 November and 1.61x on 25 November. That's
when liquidity halved, and volume went up a bit too.

I don't know why liquidity halved or why volume fell, and this is only one pool.
The 9 November volume was about three times higher than on any day after it, so
how big the fall looks depends on where you start. From 10 November, volume fell
by about 83%.

### What's behind SOL / USDC's jumps (HTvj...ashR), 9 to 29 November 2026

![SOL / USDC breakdown](pool_breakdown_htvj.png)

This pool reached about 63x on 17 November, so I ran the same split on it.

| Measure | 9 Nov | 17 Nov (peak) | 29 Nov |
|---|---|---|---|
| 24h volume | \$0.55M | \$14.25M | \$6.06M |
| Liquidity | \$175k | \$226k | \$191k |
| Volume / liquidity | 3.12x | 63.10x | 31.76x |

It was mostly volume. Liquidity moved much less: it stayed between about \$142k
and \$255k, less than a 2x gap between its lowest and highest days, while daily
volume went from \$0.55M to \$14.25M, about 26x. From 9 November to the peak,
volume rose about 26 times and liquidity rose about 29%, which pulled the ratio
down a little. The ratio itself rose about 20 times. That's different from STONK
/ SOL, where liquidity also halved in a single day.

I don't know what caused the spike on 17 November. \$14M of volume on about \$226k
of liquidity is a lot, and I'd like to check it against Meteora's own numbers for
this pool. The 9 November volume was also low, so the rise from there looks
bigger than it is. Counting from 10 November, volume is up about 208%.

## What I don't know yet
- I only have a couple of weeks of data, so nothing here is much of a proper trend.
- I scheduled the daily fetch for 1pm Nigeria time. In practice GitHub has been
  starting it anywhere from about 8pm to just after midnight. The docs say
  scheduled runs can be delayed when it's busy, so the snapshot time varies by a
  few hours.

## Next

- Save volume and liquidity next to efficiency, and plot them for STONK / SOL
  to see what's behind its fall.
- Add fee yield.
- Learn SQL with DuckDB and query the history with it.

## Tests

Run `pytest`. The tests cover the ranking, the liquidity filter, the snapshot
copy, the trend logic and the helper functions behind the charts.

## Note on tools

I used AI assistants (Claude and Google AI) to review my code and help with
drafts. I made the decisions myself: the liquidity cutoff, matching pools by
address, which data to pull, and running the tests.
