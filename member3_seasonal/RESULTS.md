# Member 3 — Seasonal results

**Question:** How does the evening departure-delay penalty vary by season?

Rates combine the 2022–2025 reporting flights in the team's summary. The evening penalty is the evening rate minus the morning rate in **percentage points (pp)**. Numerators and denominators are pooled before division.

| Season | Morning flights | Morning delay rate | Evening flights | Evening delay rate | Penalty |
|---|---:|---:|---:|---:|---:|
| Winter | 2,462,534 | 14.50% | 1,380,287 | 27.56% | 13.06 pp |
| Spring | 2,663,432 | 12.91% | 1,578,101 | 31.15% | 18.24 pp |
| Summer | 2,742,919 | 14.61% | 1,643,743 | 39.58% | 24.97 pp |
| Fall | 2,692,061 | 10.38% | 1,502,827 | 23.84% | 13.45 pp |

![Morning and evening delay rates](plots/01_seasonal_delay_rates.png)

![Seasonal evening penalty](plots/02_seasonal_evening_penalty.png)

## Check within each calendar year

| Year | Winter | Spring | Summer | Fall |
|---|---:|---:|---:|---:|
| 2022 | 12.64 pp | 18.47 pp | 22.68 pp | 13.75 pp |
| 2023 | 12.39 pp | 18.30 pp | 24.68 pp | 12.61 pp |
| 2024 | 13.36 pp | 18.89 pp | 25.25 pp | 11.09 pp |
| 2025 | 13.97 pp | 17.32 pp | 27.16 pp | 16.52 pp |

![Yearly seasonal penalties](plots/03_seasonal_penalty_by_year.png)

## Interpretation for the report or presentation

Among 16,665,904 included morning/evening flights, evening departure-delay rates exceed morning rates in all four seasons. Summer has the largest pooled gap (24.97 pp), and it has the largest gap separately in each of the four years. This is a descriptive association. Summer weather, air-traffic volume, and disruptions accumulated during the day are possible explanations, but this dataset has no weather or daily flight sequence variables to test them.

**中文要点：** 四季的晚间延误率都高于上午；夏季差距最大，而且在 2022、2023、2024、2025 每一年都最大。天气等原因只能作为假设，不能由这份汇总数据证明。

## Data scope and caveats

- Input contains Year × Airline × Season × Region × TimeOfDay counts. All reporting airlines and regions in the shared file are included.
- Morning is scheduled 06:00–11:59; evening is scheduled 18:00–23:59. Upstream cleaning excludes cancelled flights and records without usable delay data.
- Spring = March–May, summer = June–August, fall = September–November, winter = December–February. The Year label is a calendar year, so winter here joins December with January–February of the *same* year.
- These are unadjusted comparisons. Airline and region mix may differ across seasons and time windows. Member 5 analyzes adjusted associations.
- The summary has no Month column, so completeness of individual monthly source files cannot be verified from this file alone.
- Validation: 1,781 aggregate rows; SHA-256 of input `50b9d7ed6f885d5d74b01842dd417f5974f7ddd0f0b3a4c7b41061b5c0915e63`.
