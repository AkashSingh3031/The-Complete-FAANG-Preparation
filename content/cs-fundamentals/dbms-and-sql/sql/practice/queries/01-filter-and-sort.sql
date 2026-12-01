-- Employees earning more than 100000, highest paid first (ties by name).
SELECT emp_name, salary
FROM employees
WHERE salary > 100000
ORDER BY salary DESC, emp_name;
