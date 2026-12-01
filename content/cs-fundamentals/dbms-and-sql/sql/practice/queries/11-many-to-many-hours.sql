-- Total hours booked per project, with the number of people on it.
SELECT p.project_name, COUNT(a.emp_id) AS people, SUM(a.hours) AS total_hours
FROM projects AS p
JOIN assignments AS a ON a.project_id = p.project_id
GROUP BY p.project_name
ORDER BY total_hours DESC;
