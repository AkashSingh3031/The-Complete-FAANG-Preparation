-- Bucket employees into salary bands with CASE and count each band.
SELECT CASE
           WHEN salary >= 180000 THEN 'A: 180k+'
           WHEN salary >= 100000 THEN 'B: 100k-180k'
           ELSE 'C: under 100k'
       END AS band,
       COUNT(*) AS employees
FROM employees
GROUP BY band
ORDER BY band;
