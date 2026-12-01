-- Salary rank inside each department. DENSE_RANK gives tied salaries the same rank with no gaps.
SELECT d.dept_name, e.emp_name, e.salary,
       DENSE_RANK() OVER (PARTITION BY e.dept_id ORDER BY e.salary DESC) AS salary_rank
FROM employees AS e
JOIN departments AS d ON d.dept_id = e.dept_id
ORDER BY d.dept_name, salary_rank, e.emp_name;
