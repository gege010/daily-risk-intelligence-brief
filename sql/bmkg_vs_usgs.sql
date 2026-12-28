-- Do both agencies report the same earthquakes? Pair events less than 60 seconds apart.
-- BMKG events newer than the USGS download are left out.
SELECT
    b.time_utc AS bmkg_time_utc,
    b.area,
    b.magnitude AS bmkg_magnitude,
    q.magnitude AS usgs_magnitude,
    ROUND(b.magnitude - q.magnitude, 1) AS magnitude_gap,
    b.depth_km AS bmkg_depth_km,
    q.depth_km AS usgs_depth_km,
    q.event_id AS usgs_event_id
FROM bmkg AS b
LEFT JOIN quakes AS q
    ON ABS(strftime('%s', b.time_utc) - strftime('%s', q.time_utc)) < 60
WHERE date(b.time_utc, '+7 hours') <= (SELECT last_day FROM period)
ORDER BY b.time_utc;
