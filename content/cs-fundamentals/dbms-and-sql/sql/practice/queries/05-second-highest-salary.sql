-- Second highest DISTINCT salary (classic interview question).
SELECT MAX(salary) AS second_highest
FROM employees
WHERE salary < (SELECT MAX(salary) FROM employees);
