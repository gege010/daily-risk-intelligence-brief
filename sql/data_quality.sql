-- One row per check. "found" counts rows that need care, out of "checked".
SELECT 'Register: same source link and time twice' AS check_name,
       COUNT(*) - COUNT(DISTINCT url || waktu) AS found, COUNT(*) AS checked FROM register
UNION ALL
SELECT 'Register: news still waiting for confirmation',
       SUM(verifikasi = 'Terbatas'), COUNT(*) FROM register WHERE sumber = 'ANTARA'
UNION ALL
SELECT 'Register: news without a specific region',
       SUM(lokasi = 'Indonesia'), COUNT(*) FROM register WHERE sumber = 'ANTARA'
UNION ALL
SELECT 'Headlines: same link twice', COUNT(*) - COUNT(DISTINCT url), COUNT(*) FROM headlines
UNION ALL
SELECT 'Headlines: video pages, no article text', SUM(url LIKE '%/video/%'), COUNT(*) FROM headlines
UNION ALL
SELECT 'BMKG: no coordinates kept (collected before 28 Dec 2026)',
       SUM(latitude IS NULL), COUNT(*) FROM bmkg
UNION ALL
SELECT 'BMKG: no USGS event within 60 seconds',
       SUM(NOT EXISTS (SELECT 1 FROM quakes AS q WHERE
           ABS(strftime('%s', b.time_utc) - strftime('%s', q.time_utc)) < 60)), COUNT(*)
FROM bmkg AS b WHERE date(b.time_utc, '+7 hours') <= (SELECT last_day FROM period)
UNION ALL
SELECT 'USGS: missing time, position, depth or magnitude',
       SUM(time_utc IS NULL OR latitude IS NULL OR longitude IS NULL
           OR depth_km IS NULL OR magnitude IS NULL), COUNT(*) FROM quakes
UNION ALL
SELECT 'USGS: depth is exactly 10 or 35 km, often a default value',
       SUM(depth_km IN (10, 35)), COUNT(*) FROM quakes;
