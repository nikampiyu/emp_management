-- Create the main database
CREATE DATABASE employee_management;

USE employee_management;

-- 1. Departments Table
CREATE TABLE Departments (
    dept_id INT AUTO_INCREMENT PRIMARY KEY,
    dept_name VARCHAR(50) NOT NULL
);

-- 2. Employees Table
CREATE TABLE Employees (
    emp_id INT AUTO_INCREMENT PRIMARY KEY,
    first_name VARCHAR(50),
    last_name VARCHAR(50),
    email VARCHAR(100),
    phone VARCHAR(20),
    dept_id INT,
    salary DECIMAL(10, 2),
    FOREIGN KEY (dept_id) REFERENCES Departments(dept_id)
);

-- 3. Salary Log Table (for auditing purposes)
CREATE TABLE SalaryLog (
    log_id INT AUTO_INCREMENT PRIMARY KEY,
    emp_id INT,
    old_salary DECIMAL(10, 2),
    new_salary DECIMAL(10, 2),
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (emp_id) REFERENCES Employees(emp_id)
);

-- 4. EmployeeLog Table (to track all CRUD operations on employees)
CREATE TABLE EmployeeLog (
    log_id INT AUTO_INCREMENT PRIMARY KEY,
    action VARCHAR(50),
    emp_id INT,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (emp_id) REFERENCES Employees(emp_id)
);

-- 5. Projects Table (for demonstrating joins and nested queries)
CREATE TABLE Projects (
    project_id INT AUTO_INCREMENT PRIMARY KEY,
    project_name VARCHAR(100),
    budget DECIMAL(15, 2)
);

-- 6. EmployeeProjects Table (many-to-many relationship between employees and projects)
CREATE TABLE EmployeeProjects (
    emp_id INT,
    project_id INT,
    FOREIGN KEY (emp_id) REFERENCES Employees(emp_id),
    FOREIGN KEY (project_id) REFERENCES Projects(project_id),
    PRIMARY KEY (emp_id, project_id)
);

-- 7. Department Budget Log Table (for views and procedures)
CREATE TABLE DeptBudgetLog (
    log_id INT AUTO_INCREMENT PRIMARY KEY,
    dept_id INT,
    total_budget DECIMAL(15, 2),
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (dept_id) REFERENCES Departments(dept_id)
);

DELIMITER $$

CREATE TRIGGER log_employee_insert
AFTER INSERT ON Employees
FOR EACH ROW
BEGIN
    INSERT INTO EmployeeLog (action, emp_id, timestamp)
    VALUES ('INSERT', NEW.emp_id, NOW());
END$$

DELIMITER ;

DELIMITER $$

CREATE TRIGGER log_employee_update
AFTER UPDATE ON Employees
FOR EACH ROW
BEGIN
    INSERT INTO EmployeeLog (action, emp_id, timestamp)
    VALUES ('UPDATE', NEW.emp_id, NOW());
END$$

DELIMITER ;

DELIMITER $$

CREATE TRIGGER log_employee_delete
AFTER DELETE ON Employees
FOR EACH ROW
BEGIN
    INSERT INTO EmployeeLog (action, emp_id, timestamp)
    VALUES ('DELETE', OLD.emp_id, NOW());
END$$

DELIMITER ;

DELIMITER $$

CREATE TRIGGER log_salary_update
AFTER UPDATE ON Employees
FOR EACH ROW
BEGIN
    IF OLD.salary != NEW.salary THEN
        INSERT INTO SalaryLog (emp_id, old_salary, new_salary, timestamp)
        VALUES (NEW.emp_id, OLD.salary, NEW.salary, NOW());
    END IF;
END$$

DELIMITER ;

DELIMITER $$

CREATE PROCEDURE update_department_budget(IN dept_id INT)
BEGIN
    DECLARE total_budget DECIMAL(15,2);
    
    -- Calculate total budget based on department projects
    SELECT SUM(budget) INTO total_budget
    FROM Projects p
    JOIN EmployeeProjects ep ON p.project_id = ep.project_id
    JOIN Employees e ON ep.emp_id = e.emp_id
    WHERE e.dept_id = dept_id;
    
    -- Insert the result into the DeptBudgetLog table
    INSERT INTO DeptBudgetLog (dept_id, total_budget)
    VALUES (dept_id, total_budget);
END$$

DELIMITER ;

DELIMITER $$

CREATE PROCEDURE update_salaries_by_department(IN dept INT, IN percentage_increase DECIMAL(4,2))
BEGIN
    -- Update the salary of all employees in a department by a percentage
    UPDATE Employees
    SET salary = salary + (salary * (percentage_increase / 100))
    WHERE dept_id = dept;
END$$

DELIMITER ;

DELIMITER $$

-- View to get employee information along with department names
CREATE VIEW EmployeeDepartment AS
SELECT e.emp_id, e.first_name, e.last_name, e.email, e.phone, d.dept_name, e.salary
FROM Employees e
JOIN Departments d ON e.dept_id = d.dept_id;

DELIMITER $$

CREATE PROCEDURE calculate_avg_salary_by_department()
BEGIN
    DECLARE done INT DEFAULT 0;
    DECLARE dept_id INT;
    DECLARE dept_avg_salary DECIMAL(10, 2);
    DECLARE dept_cursor CURSOR FOR
        SELECT dept_id FROM Departments;
    
    DECLARE CONTINUE HANDLER FOR NOT FOUND SET done = 1;

    OPEN dept_cursor;
    
    fetch_loop: LOOP
        FETCH dept_cursor INTO dept_id;
        IF done THEN
            LEAVE fetch_loop;
        END IF;
        
        -- Calculate average salary for each department
        SELECT AVG(salary) INTO dept_avg_salary
        FROM Employees WHERE dept_id = dept_id;
        
        -- Output the result
        SELECT CONCAT('Department ', dept_id, ': Average Salary = ', dept_avg_salary) AS dept_salary_report;
    END LOOP;
    
    CLOSE dept_cursor;
END$$

DELIMITER ;

-- Query to find employees whose salary is above the department's average salary
SELECT e.first_name, e.last_name, e.salary, d.dept_name
FROM Employees e
JOIN Departments d ON e.dept_id = d.dept_id
WHERE e.salary > (
    SELECT AVG(salary)
    FROM Employees
    WHERE dept_id = e.dept_id
);

-- Query to get all employees along with their assigned projects
SELECT e.first_name, e.last_name, p.project_name
FROM Employees e
JOIN EmployeeProjects ep ON e.emp_id = ep.emp_id
JOIN Projects p ON ep.project_id = p.project_id;
