-- Each employee with their department name (employees without a department are dropped).
SELECT e.emp_name, d.dept_name
FROM employees AS e
JOIN departments AS d ON d.dept_id = e.dept_id
ORDER BY d.dept_name, e.emp_name;
