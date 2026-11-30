# Airline Analysis
## Research Question

Does the difference between evening and morning departure-delay
rates vary across airlines?

## Data

This analysis uses `summary-2022-2025.csv` from the repository root. This dataset is based on the “Reporting Carrier On-Time Performance” data from the U.S. Bureau of Transportation Statistics (BTS) and covers flight data from 2022 to 2025.

Each line in the summary file represents a combination of year, airline, season, region, and time period. For each combination, the file includes the total number of flights covered and the number of flights delayed by at least 15 minutes. Morning flights are those with scheduled departure times between 06:00 and 11:59 local time. Evening flights are those with scheduled departure times between 18:00 and 23:59 local time. During data cleaning, the following were excluded: canceled flights, flights originating outside the 50 U.S. states and the District of Columbia, and
records lacking valid departure delay information.

BTS data source and variable definitions:
https://www.transtats.bts.gov/Fields.asp?gnoyr_VQ=FGJ

## Run

To run a task on CHTC, navigate from the root directory of the codebase to the analysis directory, and then submit the task:
```bash
cd member2_airline_analysis
condor_submit airline_analysis.sub
condor_q
```
The submitted file will transfer `airline_analysis.R` and
`summary-2022-2025.csv` to the execution node. The shell script `airline_analysis.sh` will run the R analysis. Check the output, errors, and log files:
```bash
cat airline_analysis.out
cat airline_analysis.err
cat airline_analysis.log
```

## Method

The data was grouped by airline and time of day. For each group, the total number of flights and the number of delayed flights were tallied by year, season, and region. The total number of flights is calculated by combining figures from different years, seasons, and regions. 
Calculation of the Departure Delay Rate
The formula is as follows:

$$
\text{Delay rate} =
\frac{\text{Number of delayed flights}}
{\text{Total number of flights included in the statistics}} \times 100\%.
$$

Aggregating the number of flights before calculating the ratio ensures that each flight included in the statistics is given equal weight. Compare the top ten airlines with the highest total number of morning and evening flights.
For each selected airline, the evening penalty is defined as:

$$
\text{Evening penalty} =
\text{Evening delay rate} - \text{Morning delay rate}.
$$

The evening penalty score is expressed in percentage points. Airlines are ranked based on this difference, and bar charts are used to compare morning and evening delay rates, while also displaying the evening penalty score rankings.

## Results

Among the 10 selected airlines, each had a higher evening departure delay rate than in the morning. WN had the highest evening penalty, at 28.76 percentage points. Its morning delay rate was approximately 12.32%, its evening rate was 41.08%. OO had the smallest evening penalty, at 5.89 percentage points. Its morning and evening delay rates were approximately 13.19% and 19.08%, respectively.

## Output Files

- `airline_analysis.R`: Reads the grouped flight data,
  calculates delay rates and evening penalties, ranks the
  selected airlines, and creates the figures.

- `airline_analysis.sh`: Runs the R analysis with `Rscript`.

- `airline_analysis.sub`: Defines and submits the HTCondor job.

- `airline_ranking.csv`: Contains the selected airlines, flight
  counts, delay rates, and evening penalties, ordered by penalty.

- `airline_rates.png`: Compares morning and evening departure-delay
  rates for the 10 selected airlines.

- `airline_penalty.png`: Displays the evening penalty ranking
  for the 10 selected airlines.

## Limitations

The analysis combines data from 2022 through 2025 and covers only the ten airlines with the highest total number of flights; therefore, it may not be representative of smaller airlines.

This study combines flight data from 2022 to 2025 for analysis; since it does not include year-by-year comparisons, which cannot demonstrate consistency.

This analysis did not test whether the differences among airlines were statistically significant. There are many confounding variables associated with flight delays, and this analysis did not take all of them into account. Therefore, the conclusions should not be interpreted as evidence that the airlines themselves caused the observed differences in delay rates.
