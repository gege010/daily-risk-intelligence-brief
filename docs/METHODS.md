# Methods in plain language

**Exposure.** For each provincial capital, count the days with at least one earthquake of M5 or more, no deeper than 70 km, within 150 km. Distance is the shortest path over the Earth's surface (haversine formula). Days are used instead of earthquakes because aftershocks arrive in clusters: Mataram had 40 earthquakes on 24 days. Results for 100 km and 200 km are saved beside the main ones to show how much the ranking depends on the radius. A capital that ranks high at every radius is a safer choice than one that leads at only one.

**Default depths.** USGS often enters exactly 10 or 35 km when it cannot measure the depth. Many of these earthquakes may be deeper than recorded, so the ranking is also counted without them.

**Site check.** For each BMKG earthquake, find the closest site. It is flagged when it meets the same rule as the exposure ranking: within 150 km and no deeper than 70 km. The rule asks for a status check. It does not say that the site was shaken or damaged.

**Trend.** For every day, add up the M5+ earthquakes in that day and the 29 days before it. Comparing the latest total with every other day in ten years shows whether it is unusual. The SQL uses a calendar table so that quiet days count as zero, and a window function for the running total.

**Twelve-month periods.** Each period ends on the same calendar date. Dividing the age in days by 365.25 looks equivalent but puts 366 days in the latest period.

**Matching two agencies.** BMKG and USGS use different event numbers, so events are paired when their times differ by less than 60 seconds. This works for M5+ earthquakes because few happen that close together. The check lists any event without a partner.

**Cohen's kappa.** Two raters who often use the same label will agree sometimes by luck. Kappa is the share of the remaining agreement they achieved: 0 means no better than chance and 1 means full agreement.

**Weighted kappa.** Impact is an ordered scale, so scoring 1 against 2 is a smaller miss than 1 against 5. Linear weights make the cost equal to the number of steps between the two scores.

**Intervals for kappa.** The 50 headlines are resampled 2,000 times and kappa is recalculated each time. The middle 95% of those values is the interval. It is wide because 50 headlines from one day is a small sample.

**What stays separate.** The register holds only items a brief was written from. The USGS history lives in its own file and database table and is never copied into the register.
