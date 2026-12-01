CREATE DATABASE IF NOT EXISTS employee_db;
USE employee_db;

CREATE TABLE IF NOT EXISTS employees (
    id INT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    dept VARCHAR(60) NOT NULL,
    salary DECIMAL(10, 2) NOT NULL
);

INSERT IGNORE INTO employees (id, name, dept, salary) VALUES
(1, 'Krishna Mansata', 'IT', 55000.00),
(2, 'Riya Patel', 'HR', 42000.00),
(3, 'Anaya Singh', 'Finance', 48000.00),
(4, 'Gurleen Kaur', 'Marketing', 46000.00),
(5, 'Hemant Raut', 'IT', 60000.00);
