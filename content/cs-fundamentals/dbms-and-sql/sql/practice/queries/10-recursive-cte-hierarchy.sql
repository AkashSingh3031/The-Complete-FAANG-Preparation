-- Reporting chain below Asha (emp_id 1) with the depth of each person.
WITH RECURSIVE chain (emp_id, emp_name, depth) AS (
    SELECT emp_id, emp_name, 0 FROM employees WHERE emp_id = 1
    UNION ALL
    SELECT e.emp_id, e.emp_name, c.depth + 1
    FROM employees AS e
    JOIN chain AS c ON e.manager_id = c.emp_id
)
SELECT depth, emp_name FROM chain ORDER BY depth, emp_name;
