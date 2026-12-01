-- Departments that have no employees (anti-join with LEFT JOIN ... IS NULL).
SELECT d.dept_name
FROM departments AS d
LEFT JOIN employees AS e ON e.dept_id = d.dept_id
WHERE e.emp_id IS NULL;
