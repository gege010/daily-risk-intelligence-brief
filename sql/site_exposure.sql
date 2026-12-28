-- Which provincial capitals had the most shallow M5+ earthquakes nearby in ten years?
-- Ranked by active days, because one big earthquake can add dozens of aftershocks.
SELECT
    RANK() OVER (ORDER BY COUNT(DISTINCT CASE WHEN n.km <= 150 THEN q.day_wib END) DESC) AS rank,
    s.city,
    s.province,
    COUNT(DISTINCT CASE WHEN n.km <= 150 THEN q.day_wib END) AS active_days_150km,
    COUNT(CASE WHEN n.km <= 150 THEN q.event_id END) AS quakes_150km,
    MAX(CASE WHEN n.km <= 150 THEN q.magnitude END) AS strongest_150km,
    MAX(CASE WHEN n.km <= 150 THEN q.day_wib END) AS latest_150km,
    COUNT(DISTINCT CASE WHEN n.km <= 100 THEN q.day_wib END) AS active_days_100km,
    COUNT(DISTINCT q.day_wib) AS active_days_200km
FROM sites AS s
LEFT JOIN site_quakes AS n ON n.city = s.city
LEFT JOIN quakes AS q
    ON q.event_id = n.event_id AND q.magnitude >= 5 AND q.depth_km <= 70
GROUP BY s.city, s.province
ORDER BY active_days_150km DESC, quakes_150km DESC, s.city;
