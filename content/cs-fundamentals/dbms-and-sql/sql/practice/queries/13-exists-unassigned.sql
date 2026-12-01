-- Employees who are not assigned to any project (NOT EXISTS is NULL-safe, unlike NOT IN).
SELECT e.emp_name
FROM employees AS e
WHERE NOT EXISTS (SELECT 1 FROM assignments AS a WHERE a.emp_id = e.emp_id)
ORDER BY e.emp_name;
