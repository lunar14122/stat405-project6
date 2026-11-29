# Member 3 — Seasonal Analysis

**Question:** How does the evening departure-delay penalty vary across the four seasons?

The team's `summary-2022-2025.csv` is the only input. It contains aggregated counts, so this analysis does **not** download the monthly BTS files or run CHTC jobs. See [RESULTS.md](RESULTS.md) for the findings, tables, and charts.

## Run

From the repository root:

```bash
python3 -m venv member3_seasonal/.venv
source member3_seasonal/.venv/bin/activate
python -m pip install -r member3_seasonal/requirements.txt
python member3_seasonal/seasonal_analysis.py
```

If your current Python environment already has Matplotlib, `python member3_seasonal/seasonal_analysis.py` is sufficient. The script accepts `--input PATH` and `--output-dir PATH` if needed. It works from any current directory because the defaults are relative to the script.

## Method

Each input row is one `Year × Airline × Season × Region × TimeOfDay` group. The upstream processing uses scheduled departure times: Morning 06:00–11:59, Evening 18:00–23:59. It marks a departure delay of at least 15 minutes, excludes cancelled flights and unusable delay records, and assigns March–May to Spring, June–August to Summer, September–November to Fall, and December–February to Winter. See [`../getandclean.sh`](../getandclean.sh).

We combine all reporting airlines and regions. For each season and time period, we sum `DelayedFlights` and `TotalFlights` across years and other groups, then calculate:

```text
DelayRatePct = 100 × sum(DelayedFlights) / sum(TotalFlights)
EveningPenaltyPP = EveningDelayRatePct − MorningDelayRatePct
```

`PP` means **percentage points**, not a relative percent increase. We never take an unweighted average of the input `DelayRate` column. Annual results repeat the same calculation separately for each calendar year. December, January, and February within a row's `Year` are grouped under that calendar year; this is not a continuous winter spanning two years.

The script validates the input columns, aggregate keys, count bounds, stored rates, every year–season–time combination, and conservation of totals between seasonal and annual summaries. It records the input hash and row count in `RESULTS.md`.

## Deliverables

| Path | Purpose |
|---|---|
| `seasonal_analysis.py` | Reproducible calculation and plots |
| `tables/seasonal_rates.csv` | Four pooled seasonal rows, including numerator and denominator |
| `tables/seasonal_by_year.csv` | 16 calendar-year × season rows |
| `plots/01_seasonal_delay_rates.png` | Morning vs. evening rates for the presentation |
| `plots/02_seasonal_evening_penalty.png` | Difference by season |
| `plots/03_seasonal_penalty_by_year.png` | Descriptive consistency across 2022–2025 |
| `plots/*.svg` | Scalable copies of the three figures |
| `RESULTS.md` | Generated explanation and figures |

The observed seasonal differences are unadjusted associations. Weather, accumulated disruptions, airline mix, and region mix may help explain them, but this summary cannot test weather or establish causation. Member 5's model addresses adjusted associations. The input has no month identifier, so this analysis cannot independently verify each of the 48 source files.
