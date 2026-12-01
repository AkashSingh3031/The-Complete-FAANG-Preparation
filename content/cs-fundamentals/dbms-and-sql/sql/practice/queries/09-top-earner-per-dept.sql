-- Highest paid employee(s) per department using a CTE + window function (ties are all returned).
WITH ranked AS (
    SELECT dept_id, emp_name, salary,
           RANK() OVER (PARTITION BY dept_id ORDER BY salary DESC) AS rnk
    FROM employees
    WHERE dept_id IS NOT NULL
)
SELECT d.dept_name, r.emp_name, r.salary
FROM ranked AS r
JOIN departments AS d ON d.dept_id = r.dept_id
WHERE r.rnk = 1
ORDER BY d.dept_name;
