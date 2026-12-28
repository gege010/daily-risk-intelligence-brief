-- M5+ earthquakes in each 12-month period ending on the last day of data.
WITH aged AS (
    SELECT q.*, CAST((julianday(p.last_day) - julianday(q.day_wib)) / 365.25 AS INT) AS years_back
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
