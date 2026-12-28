-- Which recent BMKG earthquakes were close enough to a site to ask for a status check?
-- Same rule as the exposure ranking: within 150 km and no deeper than 70 km.
SELECT
    day_wib,
    magnitude,
    depth_km,
    area,
    nearest_city,
    nearest_km,
    (nearest_km <= 150 AND depth_km <= 70) AS check_site
FROM bmkg
WHERE latitude IS NOT NULL
ORDER BY time_utc;
