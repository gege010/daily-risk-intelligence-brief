-- From all headlines on 22 December 2026 to the ones worth a manager's time.
SELECT 1 AS step, 'Headlines collected' AS stage, COUNT(*) AS headlines FROM headlines
UNION ALL
SELECT 2, 'Matched the hazard keywords', SUM(passed_filter) FROM headlines
UNION ALL
SELECT 3, 'Selected for the register',
       COUNT(*) FROM register WHERE sumber = 'ANTARA' AND tanggal = '2026-12-22'
ORDER BY step;
