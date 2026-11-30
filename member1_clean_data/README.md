# Member 1: Data Cleaning and CHTC

[summary-2022-2025.csv](summary-2022-2025.csv) is the analysis dataset.
It summarizes 48 months of BTS flight data in 1,781 groups by year,
airline, season, departure region, and scheduled time of day.

To reproduce the dataset, run `condor_submit getandclean_all.sub` from
this directory on CHTC. After all 48 monthly CSVs return, run
`python3 merge_summaries.py`.

All 48 jobs completed successfully. [The job metrics](flight-job-metrics.txt)
show a median runtime of 26 seconds and median recorded memory usage of 20 MB.
