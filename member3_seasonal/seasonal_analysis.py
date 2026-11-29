"""Member 3: descriptive seasonal departure-delay analysis.

Run from anywhere with: python member3_seasonal/seasonal_analysis.py
The input is the team's small, already-aggregated CSV; no BTS downloads occur.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
from collections import defaultdict
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt


SEASONS = ("Winter", "Spring", "Summer", "Fall")
PERIODS = ("Morning", "Evening")
YEARS = (2022, 2023, 2024, 2025)
REQUIRED = {
    "Year", "Airline", "Season", "Region", "TimeOfDay",
    "TotalFlights", "DelayedFlights", "DelayRate",
}
MORNING_COLOR = "#147D9B"
EVENING_COLOR = "#D46220"


def percent(pair: list[int]) -> float:
    return 100 * pair[1] / pair[0]


def read_counts(path: Path):
    seasonal = defaultdict(lambda: [0, 0])
    annual = defaultdict(lambda: [0, 0])
    unique_keys = set()
    rows = 0

    with path.open(newline="", encoding="utf-8-sig") as stream:
        reader = csv.DictReader(stream)
        missing = REQUIRED - set(reader.fieldnames or [])
        if missing:
            raise ValueError(f"Missing columns: {sorted(missing)}")

        for row in reader:
            rows += 1
            year = int(row["Year"])
            season = row["Season"]
            period = row["TimeOfDay"]
            key = (year, row["Airline"], season, row["Region"], period)
            total = int(row["TotalFlights"])
            delayed = int(row["DelayedFlights"])

            if year not in YEARS or season not in SEASONS or period not in PERIODS:
                raise ValueError(f"Unexpected year, season, or period: {key}")
            if key in unique_keys:
                raise ValueError(f"Duplicate aggregate group: {key}")
            if not 0 <= delayed <= total or total == 0:
                raise ValueError(f"Invalid flight counts: {key}")
            if abs(float(row["DelayRate"]) - delayed / total) > 1e-9:
                raise ValueError(f"Stored rate disagrees with counts: {key}")
            unique_keys.add(key)

            for target in (seasonal[(season, period)], annual[(year, season, period)]):
                target[0] += total
                target[1] += delayed

    if rows == 0:
        raise ValueError("Input has no data rows")
    for season in SEASONS:
        for period in PERIODS:
            if seasonal[(season, period)][0] == 0:
                raise ValueError(f"Missing {season} {period} flights")
    for year in YEARS:
        for season in SEASONS:
            for period in PERIODS:
                if annual[(year, season, period)][0] == 0:
                    raise ValueError(f"Missing {year} {season} {period} flights")

    overall = sum(pair[0] for pair in seasonal.values())
    if overall != sum(pair[0] for pair in annual.values()):
        raise ValueError("Annual and seasonal totals differ")
    return seasonal, annual, rows, overall


def write_csv(path: Path, header: list[str], rows: list[list]):
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream)
        writer.writerow(header)
        writer.writerows(rows)


def save_figure(fig, directory: Path, name: str):
    fig.savefig(directory / f"{name}.png", dpi=200, bbox_inches="tight")
    fig.savefig(directory / f"{name}.svg", bbox_inches="tight")
    plt.close(fig)


def make_plots(seasonal, annual, directory: Path):
    plt.rcParams.update({"font.size": 11, "axes.spines.top": False,
                         "axes.spines.right": False})
    x = list(range(len(SEASONS)))
    morning = [percent(seasonal[(season, "Morning")]) for season in SEASONS]
    evening = [percent(seasonal[(season, "Evening")]) for season in SEASONS]
    penalties = [e - m for m, e in zip(morning, evening)]

    fig, ax = plt.subplots(figsize=(8, 5))
    bars_m = ax.bar([i - .2 for i in x], morning, .4,
                    color=MORNING_COLOR, label="Morning (06:00–11:59)")
    bars_e = ax.bar([i + .2 for i in x], evening, .4,
                    color=EVENING_COLOR, label="Evening (18:00–23:59)")
    ax.bar_label(bars_m, fmt="%.1f%%", padding=3, fontsize=9)
    ax.bar_label(bars_e, fmt="%.1f%%", padding=3, fontsize=9)
    ax.set_xticks(x, SEASONS)
    ax.set_ylim(0, max(evening) * 1.17)
    ax.set_ylabel("Departure delay rate (%)")
    ax.set_title("Morning vs. evening delays by season, 2022–2025")
    ax.legend(frameon=False, loc="upper left")
    ax.grid(axis="y", alpha=.2)
    ax.set_axisbelow(True)
    save_figure(fig, directory, "01_seasonal_delay_rates")

    fig, ax = plt.subplots(figsize=(8, 4.8))
    bars = ax.bar(SEASONS, penalties, color=["#7398AC", "#7398AC",
                                             EVENING_COLOR, "#7398AC"])
    ax.bar_label(bars, labels=[f"{p:.1f} pp" for p in penalties],
                 padding=3, fontsize=10)
    ax.set_ylim(0, max(penalties) * 1.23)
    ax.set_ylabel("Evening minus morning (percentage points)")
    ax.set_title("Evening delay penalty is largest in summer")
    ax.grid(axis="y", alpha=.2)
    ax.set_axisbelow(True)
    save_figure(fig, directory, "02_seasonal_evening_penalty")

    fig, ax = plt.subplots(figsize=(8, 5))
    colors = {"Winter": "#437EA3", "Spring": "#5C9C62",
              "Summer": EVENING_COLOR, "Fall": "#9271AC"}
    for season in SEASONS:
        values = [percent(annual[(year, season, "Evening")])
                  - percent(annual[(year, season, "Morning")])
                  for year in YEARS]
        ax.plot(YEARS, values, marker="o", linewidth=2.3,
                label=season, color=colors[season])
    ax.set_xticks(YEARS)
    ax.set_ylim(0, 31)
    ax.set_xlabel("Calendar year")
    ax.set_ylabel("Evening penalty (percentage points)")
    ax.set_title("Seasonal evening penalty in each year")
    ax.legend(frameon=False, ncol=4, loc="upper center")
    ax.grid(alpha=.22)
    save_figure(fig, directory, "03_seasonal_penalty_by_year")


def main():
    folder = Path(__file__).resolve().parent
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path,
                        default=folder.parent / "summary-2022-2025.csv")
    parser.add_argument("--output-dir", type=Path, default=folder)
    args = parser.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)
    tables = args.output_dir / "tables"
    plots = args.output_dir / "plots"
    tables.mkdir(exist_ok=True)
    plots.mkdir(exist_ok=True)

    seasonal, annual, rows, overall = read_counts(args.input)
    pooled_rows = []
    yearly_rows = []
    for season in SEASONS:
        morning = seasonal[(season, "Morning")]
        evening = seasonal[(season, "Evening")]
        pooled_rows.append([season, *morning, f"{percent(morning):.4f}",
                            *evening, f"{percent(evening):.4f}",
                            f"{percent(evening) - percent(morning):.4f}"])

    for year in YEARS:
        for season in SEASONS:
            morning = annual[(year, season, "Morning")]
            evening = annual[(year, season, "Evening")]
            yearly_rows.append([year, season, *morning, f"{percent(morning):.4f}",
                                *evening, f"{percent(evening):.4f}",
                                f"{percent(evening) - percent(morning):.4f}"])

    columns = ["Season", "MorningFlights", "MorningDelayed", "MorningRatePct",
               "EveningFlights", "EveningDelayed", "EveningRatePct",
               "EveningPenaltyPP"]
    write_csv(tables / "seasonal_rates.csv", columns, pooled_rows)
    write_csv(tables / "seasonal_by_year.csv", ["Year", *columns], yearly_rows)
    make_plots(seasonal, annual, plots)

    markdown = [
        "# Member 3 — Seasonal results", "",
        "**Question:** How does the evening departure-delay penalty vary by season?", "",
        "Rates combine the 2022–2025 reporting flights in the team's summary. "
        "The evening penalty is the evening rate minus the morning rate in "
        "**percentage points (pp)**. Numerators and denominators are pooled before division.", "",
        "| Season | Morning flights | Morning delay rate | Evening flights | Evening delay rate | Penalty |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for season in SEASONS:
        morning = seasonal[(season, "Morning")]
        evening = seasonal[(season, "Evening")]
        markdown.append(f"| {season} | {morning[0]:,} | {percent(morning):.2f}% | "
                        f"{evening[0]:,} | {percent(evening):.2f}% | "
                        f"{percent(evening) - percent(morning):.2f} pp |")

    markdown += [
        "", "![Morning and evening delay rates](plots/01_seasonal_delay_rates.png)", "",
        "![Seasonal evening penalty](plots/02_seasonal_evening_penalty.png)", "",
        "## Check within each calendar year", "",
        "| Year | Winter | Spring | Summer | Fall |",
        "|---|---:|---:|---:|---:|",
    ]
    for year in YEARS:
        cells = [f"{percent(annual[(year, season, 'Evening')]) - percent(annual[(year, season, 'Morning')]):.2f} pp"
                 for season in SEASONS]
        markdown.append(f"| {year} | " + " | ".join(cells) + " |")

    markdown += [
        "", "![Yearly seasonal penalties](plots/03_seasonal_penalty_by_year.png)", "",
        "## Interpretation for the report or presentation", "",
        f"Among {overall:,} included morning/evening flights, evening departure-delay "
        "rates exceed morning rates in all four seasons. Summer has the "
        f"largest pooled gap ({percent(seasonal[('Summer', 'Evening')]) - percent(seasonal[('Summer', 'Morning')]):.2f} pp), "
        "and it has the largest gap separately in each of the four years. "
        "This is a descriptive association. Summer weather, air-traffic volume, "
        "and disruptions accumulated during the day are possible explanations, "
        "but this dataset has no weather or daily flight sequence variables to test them.", "",
        "**中文要点：** 四季的晚间延误率都高于上午；夏季差距最大，"
        "而且在 2022、2023、2024、2025 每一年都最大。"
        "天气等原因只能作为假设，不能由这份汇总数据证明。", "",
        "## Data scope and caveats", "",
        "- Input contains Year × Airline × Season × Region × TimeOfDay counts. "
        "All reporting airlines and regions in the shared file are included.",
        "- Morning is scheduled 06:00–11:59; evening is scheduled 18:00–23:59. "
        "Upstream cleaning excludes cancelled flights and records without usable delay data.",
        "- Spring = March–May, summer = June–August, fall = September–November, "
        "winter = December–February. The Year label is a calendar year, so "
        "winter here joins December with January–February of the *same* year.",
        "- These are unadjusted comparisons. Airline and region mix may differ "
        "across seasons and time windows. Member 5 analyzes adjusted associations.",
        "- The summary has no Month column, so completeness of individual "
        "monthly source files cannot be verified from this file alone.",
        f"- Validation: {rows:,} aggregate rows; SHA-256 of input "
        f"`{hashlib.sha256(args.input.read_bytes()).hexdigest()}`.", "",
    ]
    (args.output_dir / "RESULTS.md").write_text("\n".join(markdown), encoding="utf-8")
    print(f"Checked {rows:,} groups and {overall:,} flights. Results: {args.output_dir}")
    for row in pooled_rows:
        print(f"{row[0]:6s}: morning {float(row[3]):5.2f}% | "
              f"evening {float(row[6]):5.2f}% | penalty {float(row[7]):5.2f} pp")


if __name__ == "__main__":
    main()
