-- For every day: how many M5+ earthquakes happened in the 30 days up to and including it?
WITH RECURSIVE days(day) AS (
    SELECT first_day FROM period
    UNION ALL
    SELECT date(day, '+1 day') FROM days WHERE day < (SELECT last_day FROM period)
),
daily AS (
    SELECT days.day, COUNT(q.event_id) AS quakes
    FROM days
    LEFT JOIN quakes AS q ON q.day_wib = days.day AND q.magnitude >= 5
    GROUP BY days.day
)
SELECT
    day,
    quakes,
    SUM(quakes) OVER (ORDER BY day ROWS BETWEEN 29 PRECEDING AND CURRENT ROW) AS last_30_days
FROM daily
ORDER BY day;
