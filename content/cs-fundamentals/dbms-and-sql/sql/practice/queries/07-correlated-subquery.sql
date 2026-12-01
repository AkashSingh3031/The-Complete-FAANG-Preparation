-- Employees paid above the average of their own department.
SELECT e.emp_name, e.salary
FROM employees AS e
WHERE e.salary > (SELECT AVG(x.salary) FROM employees AS x WHERE x.dept_id = e.dept_id)
ORDER BY e.emp_name;
