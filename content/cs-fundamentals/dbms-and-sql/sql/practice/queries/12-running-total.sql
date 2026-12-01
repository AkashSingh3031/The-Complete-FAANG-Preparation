-- Running payroll total in order of hire date (window frame).
SELECT hire_date, emp_name, salary,
       SUM(salary) OVER (ORDER BY hire_date ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW) AS running_payroll
FROM employees
ORDER BY hire_date;
