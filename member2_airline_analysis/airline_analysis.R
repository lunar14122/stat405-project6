flights <- read.csv("summary-2022-2025.csv")
names(flights)
head(flights)
airline_summary <- aggregate(
  cbind(TotalFlights, DelayedFlights) ~ Airline + TimeOfDay,
  data = flights,
  FUN = sum
)

head(airline_summary)
airline_summary$DelayRate <-
  airline_summary$DelayedFlights / airline_summary$TotalFlights

head(airline_summary)
morning <- subset(airline_summary, TimeOfDay == "Morning")
evening <- subset(airline_summary, TimeOfDay == "Evening")
comparison <- merge(
  morning,
  evening,
  by = "Airline",
  suffixes = c("_Morning", "_Evening")
)

head(comparison)
comparison$EveningPenalty <-
  100 * (comparison$DelayRate_Evening -
         comparison$DelayRate_Morning)

head(comparison[, c("Airline", "EveningPenalty")])
ranking <- comparison[
  order(comparison$EveningPenalty, decreasing = TRUE),
]

ranking[, c("Airline", "EveningPenalty")]
comparison$TotalFlights <-
  comparison$TotalFlights_Morning +
  comparison$TotalFlights_Evening
by_flight_count <- comparison[
  order(comparison$TotalFlights, decreasing = TRUE),
]

top10 <- head(by_flight_count, 10)

top10[, c("Airline", "TotalFlights", "EveningPenalty")]
top10_ranking <- top10[
  order(top10$EveningPenalty, decreasing = TRUE),
]

top10_ranking[, c("Airline", "EveningPenalty")]
write.csv(
  top10_ranking,
  file = "airline_ranking.csv",
  row.names = FALSE
)
png("airline_penalty.png", width = 900, height = 600)

barplot(
  top10_ranking$EveningPenalty,
  names.arg = top10_ranking$Airline,
  col = "steelblue",
  main = "Evening Departure Delay Penalty by Airline",
  xlab = "Airline",
  ylab = "Evening minus morning delay rate (percentage points)"
)

dev.off()
morning_rates <- 100 * top10$DelayRate_Morning
evening_rates <- 100 * top10$DelayRate_Evening
rates <- rbind(morning_rates, evening_rates)
rates
png("airline_rates.png", width = 900, height = 600)

barplot(
  rates,
  beside = TRUE,
  names.arg = top10$Airline,
  col = c("steelblue", "orange"),
  main = "Morning and Evening Delay Rates by Airline",
  xlab = "Airline",
  ylab = "Departure delay rate (%)",
  ylim = c(0, 50),
  legend.text = c("Morning", "Evening")
)

dev.off()