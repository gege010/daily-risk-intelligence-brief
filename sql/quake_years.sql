-- M5+ earthquakes in each 12-month period ending on the last day of data.
-- Calendar dates are compared directly: dividing by 365.25 days would put one extra day
-- in the latest year.
WITH aged AS (
    SELECT q.*,
           strftime('%Y', p.last_day) - strftime('%Y', q.day_wib)
           - (strftime('%m-%d', q.day_wib) > strftime('%m-%d', p.last_day)) AS years_back
    FROM quakes AS q CROSS JOIN period AS p
    WHERE q.magnitude >= 5
)
SELECT
    date(p.last_day, '-' || years_back || ' years') AS year_ending,
    COUNT(*) AS quakes,
    COUNT(DISTINCT day_wib) AS active_days,
    MAX(magnitude) AS strongest
FROM aged CROSS JOIN period AS p
GROUP BY years_back
ORDER BY year_ending;
