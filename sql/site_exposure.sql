-- Which provincial capitals had the most shallow M5+ earthquakes nearby in ten years?
-- Ranked by active days, because one big earthquake can add dozens of aftershocks.
-- The other ranks show how much the answer depends on the radius. The last column drops
-- earthquakes at exactly 10 or 35 km, depths USGS often assigns when it cannot measure one.
WITH near AS (
    SELECT s.city, s.province, n.km, q.event_id, q.day_wib, q.magnitude, q.depth_km
    FROM sites AS s
    LEFT JOIN site_quakes AS n ON n.city = s.city
    LEFT JOIN quakes AS q
        ON q.event_id = n.event_id AND q.magnitude >= 5 AND q.depth_km <= 70
),
counted AS (
    SELECT
        city,
        province,
        COUNT(DISTINCT CASE WHEN km <= 150 THEN day_wib END) AS active_days_150km,
        COUNT(CASE WHEN km <= 150 THEN event_id END) AS quakes_150km,
        MAX(CASE WHEN km <= 150 THEN magnitude END) AS strongest_150km,
        MAX(CASE WHEN km <= 150 THEN day_wib END) AS latest_150km,
        COUNT(DISTINCT CASE WHEN km <= 100 THEN day_wib END) AS active_days_100km,
        COUNT(DISTINCT day_wib) AS active_days_200km,
        COUNT(DISTINCT CASE WHEN km <= 150 AND depth_km NOT IN (10, 35) THEN day_wib END)
            AS active_days_150km_measured_depth
    FROM near
    GROUP BY city, province
)
SELECT
    RANK() OVER (ORDER BY active_days_150km DESC) AS rank,
    city, province, active_days_150km, quakes_150km, strongest_150km, latest_150km,
    active_days_100km,
    RANK() OVER (ORDER BY active_days_100km DESC) AS rank_100km,
    active_days_200km,
    RANK() OVER (ORDER BY active_days_200km DESC) AS rank_200km,
    active_days_150km_measured_depth
FROM counted
ORDER BY active_days_150km DESC, quakes_150km DESC, city;
