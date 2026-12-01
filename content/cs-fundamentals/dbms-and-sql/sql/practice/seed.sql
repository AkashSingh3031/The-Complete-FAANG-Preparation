INSERT INTO departments (dept_id, dept_name, location) VALUES
    (1, 'Engineering', 'Bengaluru'),
    (2, 'Sales',       'Mumbai'),
    (3, 'Finance',     'Delhi'),
    (4, 'Research',    'Pune');          -- has no employees (useful for outer joins)

INSERT INTO employees (emp_id, emp_name, dept_id, manager_id, salary, hire_date) VALUES
    (1,  'Asha',   1,    NULL, 250000, '2015-03-01'),
    (2,  'Bilal',  1,    1,    180000, '2017-07-15'),
    (3,  'Chitra', 1,    1,    180000, '2018-01-10'),
    (4,  'Dev',    1,    2,    120000, '2020-06-01'),
    (5,  'Esha',   2,    1,    150000, '2016-11-20'),
    (6,  'Farhan', 2,    5,     90000, '2019-02-14'),
    (7,  'Gita',   2,    5,     95000, '2021-09-30'),
    (8,  'Hari',   3,    1,    140000, '2017-04-05'),
    (9,  'Indu',   3,    8,     85000, '2022-01-17'),
    (10, 'Jatin',  NULL, 1,     70000, '2023-05-08');   -- no department yet

INSERT INTO projects (project_id, project_name, dept_id, budget) VALUES
    (101, 'Search Revamp',  1, 900000),
    (102, 'Mobile App',     1, 600000),
    (103, 'CRM Migration',  2, 400000),
    (104, 'Audit 2024',     3, 150000);

INSERT INTO assignments (emp_id, project_id, hours) VALUES
    (2, 101, 120), (3, 101, 80), (4, 101, 200),
    (3, 102, 150), (4, 102, 60),
    (5, 103, 40),  (6, 103, 160), (7, 103, 110),
    (9, 104, 90);
