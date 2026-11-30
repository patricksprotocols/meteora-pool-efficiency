import sys
from pathlib import Path

import matplotlib.dates as mdates
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

from main import short_address
from plot_trends import daily_readings
from trend import HISTORY_DIR, build_timelines, load_snapshots

# Usage: python plot_pool.py "HTvj...ashR" pool_breakdown_htvj.png
POOL = sys.argv[1] if len(sys.argv) > 1 else "zxTp...SCLX"  # STONK / SOL
CHART_FILE = Path(__file__).parent / (sys.argv[2] if len(sys.argv) > 2 else "pool_breakdown.png")

PANELS = [
    ("volume", "24h volume (USD)"),
    ("liquidity", "Liquidity (USD)"),
    ("efficiency", "Volume / liquidity (x)"),
]


def find_pool(timelines, short):
    for address in timelines:
        if short_address(address) == short:
            return address
    return None


def money(value, _position):
    if value >= 1e6:
        return f"{value / 1e6:.1f}M"
    return f"{value / 1e3:.0f}k"


def print_change(points):
    print(f"{'':<26}{'First':>14}{'Latest':>14}{'Change':>10}")
    for field, label in PANELS:
        days = list(daily_readings(points, field).values())
        first, latest = days[0], days[-1]
        change = f"{(latest - first) / first * 100:+.1f}%" if first else "n/a"
        print(f"{label:<26}{first:>14,.2f}{latest:>14,.2f}{change:>10}")


def print_daily(points):
    volume = daily_readings(points, "volume")
    liquidity = daily_readings(points, "liquidity")
    print(f"\n{'Date':<13}{'Volume':>14}{'Liquidity':>14}{'Ratio':>8}")
    for day in volume:
        ratio = volume[day] / liquidity[day]
        print(f"{day:%d %b %Y}  {volume[day]:>14,.0f}{liquidity[day]:>14,.0f}{ratio:>8.2f}")


def plot_pool(points, title_name, out_path):
    fig, axes = plt.subplots(3, 1, sharex=True, figsize=(8, 8))
    for ax, (field, label) in zip(axes, PANELS):
        days = daily_readings(points, field)
        ax.plot(list(days), list(days.values()), marker="o")
        ax.set_ylabel(label)
        ax.set_ylim(bottom=0)
        ax.spines[["top", "right"]].set_visible(False)
        if field != "efficiency":
            ax.yaxis.set_major_formatter(FuncFormatter(money))

    axes[0].set_title(f"{title_name}: volume, liquidity and efficiency by day")
    axes[-1].xaxis.set_major_formatter(mdates.DateFormatter("%d %b"))
    fig.autofmt_xdate()
    fig.tight_layout()
    fig.savefig(out_path, dpi=150)


def main():
    snapshots = load_snapshots(HISTORY_DIR)
    if not snapshots:
        sys.exit("No snapshots found in history/. Run fetch.py first.")

    timelines = build_timelines(snapshots)
    address = find_pool(timelines, POOL)
    if address is None:
        sys.exit(f"Pool {POOL} not found. It may never have had enough liquidity.")

    points = timelines[address]
    print_change(points)
    print_daily(points)
    plot_pool(points, f"{points[-1]['name']} ({POOL})", CHART_FILE)
    print(f"\nChart saved: {CHART_FILE.name}")


if __name__ == "__main__":
    main()