-- Employees who earn more than half of their manager's salary.
SELECT e.emp_name AS employee, m.emp_name AS manager
FROM employees AS e
JOIN employees AS m ON m.emp_id = e.manager_id
WHERE e.salary * 2 > m.salary
ORDER BY e.emp_name;
