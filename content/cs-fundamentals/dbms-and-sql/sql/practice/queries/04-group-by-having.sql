-- Headcount and average salary per department, only departments with at least 3 people.
SELECT d.dept_name, COUNT(*) AS headcount, CAST(ROUND(AVG(e.salary)) AS INTEGER) AS avg_salary
FROM employees AS e
JOIN departments AS d ON d.dept_id = e.dept_id
GROUP BY d.dept_name
HAVING COUNT(*) >= 3
ORDER BY d.dept_name;
