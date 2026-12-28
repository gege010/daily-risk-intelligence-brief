-- Headlines where the two AI raters chose a different category or impact score.
SELECT h.id, h.judul AS headline, h.url,
       a.kategori AS category_a, b.kategori AS category_b,
       a.dampak AS impact_a, b.dampak AS impact_b
FROM ratings_a AS a
JOIN ratings_b AS b ON b.id = a.id
JOIN headlines AS h ON h.id = a.id
WHERE a.kategori <> b.kategori OR a.dampak <> b.dampak
ORDER BY ABS(a.dampak - b.dampak) DESC, h.id;
