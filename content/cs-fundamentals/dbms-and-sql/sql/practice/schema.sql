-- Practice schema: a small company database (SQLite dialect, also valid PostgreSQL/MySQL 8).
PRAGMA foreign_keys = ON;

CREATE TABLE departments (
    dept_id   INTEGER PRIMARY KEY,
    dept_name TEXT    NOT NULL UNIQUE,
    location  TEXT    NOT NULL
);

CREATE TABLE employees (
    emp_id     INTEGER PRIMARY KEY,
    emp_name   TEXT    NOT NULL,
    dept_id    INTEGER REFERENCES departments (dept_id),   -- NULL = not yet assigned
    manager_id INTEGER REFERENCES employees (emp_id),      -- NULL = top of the hierarchy
    salary     INTEGER NOT NULL CHECK (salary > 0),
    hire_date  TEXT    NOT NULL                            -- ISO-8601 date
);

CREATE TABLE projects (
    project_id   INTEGER PRIMARY KEY,
    project_name TEXT    NOT NULL,
    dept_id      INTEGER NOT NULL REFERENCES departments (dept_id),
    budget       INTEGER NOT NULL
);

CREATE TABLE assignments (
    emp_id     INTEGER NOT NULL REFERENCES employees (emp_id),
    project_id INTEGER NOT NULL REFERENCES projects (project_id),
    hours      INTEGER NOT NULL CHECK (hours >= 0),
    PRIMARY KEY (emp_id, project_id)
);

CREATE INDEX idx_employees_dept ON employees (dept_id);
