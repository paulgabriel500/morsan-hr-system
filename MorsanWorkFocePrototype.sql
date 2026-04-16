CREATE DATABASE Morsanhr_workforce_db;
USE Morsanhr_workforce_db;
CREATE TABLE departments (
    department_id INT AUTO_INCREMENT PRIMARY KEY,
    department_name VARCHAR(100) NOT NULL
);
INSERT INTO departments (department_name)
VALUES 
('Human Resource'),
('IT'),
('Finance'),
('Operations');
SELECT * FROM departments;

DROP TABLE employees;
CREATE TABLE employees (
    employee_id INT AUTO_INCREMENT PRIMARY KEY,
    role VARCHAR(100),
    workstation VARCHAR(150),
    full_name VARCHAR(150) NOT NULL,
    gender ENUM('Male','Female'),
    id_number VARCHAR(20) UNIQUE,
    kra_pin VARCHAR(20),
    nssf_no VARCHAR(20),
    sha_no VARCHAR(20),
    phone VARCHAR(20),
    
    bank_account_number VARCHAR(50),
    bank_name VARCHAR(100),
    bank_code VARCHAR(20),
    branch_name VARCHAR(100),
    branch_code VARCHAR(20),
    
    hire_date DATE,
    termination_date DATE,
    contract_status VARCHAR(50)
);
#preview of some table entries
SELECT * FROM employees;
SELECT full_name, gender, phone FROM employees;
SELECT full_name, hire_date, termination_date FROM employees;
#checking duplicates
SELECT id_number, COUNT(*) 
FROM employees
GROUP BY id_number
HAVING COUNT(*) > 1;

SELECT 
    employee_id,
    full_name,
    role,
    workstation,
    contract_status
FROM employees
LIMIT 10;

#pulling details f a single person
SELECT * 
FROM employees
WHERE id_number = '38385255';
#ATTENDANCE TABLE
CREATE TABLE attendance (
    attendance_id INT AUTO_INCREMENT PRIMARY KEY,
    employee_id INT,
    attendance_date DATE NOT NULL,
    status ENUM('Present', 'Absent', 'Late') NOT NULL,
    check_in TIME,
    check_out TIME,

    FOREIGN KEY (employee_id)
    REFERENCES employees(employee_id)
    ON DELETE CASCADE
);
#SAMPLE VIEW
INSERT INTO attendance (employee_id, attendance_date, status, check_in, check_out)
VALUES
(1, '2026-04-01', 'Present', '08:10:00', '17:00:00'),
(2, '2026-04-01', 'Late', '09:05:00', '17:00:00'),
(3, '2026-04-01', 'Absent', NULL, NULL);
#VIEW ATTENDANCE
SELECT * FROM attendance;
#Viewing Employee details and their attendance
SELECT 
    e.full_name,
    e.role,
    e.workstation,
    a.attendance_date,
    a.status,
    a.check_in,
    a.check_out
FROM attendance a
JOIN employees e
ON a.employee_id = e.employee_id;

#checking daily attendance summary
SELECT 
    status,
    COUNT(*) AS total
FROM attendance
WHERE attendance_date = '2026-04-01'
GROUP BY status;

#Full employee List (HR Register)
SELECT 
    employee_id,
    full_name,
    role,
    workstation,
    phone,
    contract_status
FROM employees;

#ATTENDNACE SUMMARY OVERALL
SELECT 
    status,
    COUNT(*) AS total_employees
FROM attendance
GROUP BY status;

#DAILY ATTENDANCE REPORT
SELECT 
    attendance_date,
    status,
    COUNT(*) AS total
FROM attendance
GROUP BY attendance_date, status
ORDER BY attendance_date;

#FULL EMPLOYEE ATTENDANCE DETAILS-REPORT
SELECT 
    e.full_name,
    e.role,
    e.workstation,
    a.attendance_date,
    a.status,
    a.check_in,
    a.check_out
FROM attendance a
JOIN employees e
ON a.employee_id = e.employee_id
ORDER BY a.attendance_date DESC;

#Absentee Report
SELECT 
    e.full_name,
    e.phone,
    a.attendance_date
FROM attendance a
JOIN employees e
ON a.employee_id = e.employee_id
WHERE a.status = 'Absent';

#Late Employees Report
SELECT 
    e.full_name,
    a.attendance_date,
    a.check_in
FROM attendance a
JOIN employees e
ON a.employee_id = e.employee_id
WHERE a.status = 'Late';

#Monthly attendance report
SELECT 
    MONTH(attendance_date) AS month,
    status,
    COUNT(*) AS total
FROM attendance
GROUP BY MONTH(attendance_date), status;

#Employee Attendance Count (Performance)
SELECT 
    e.full_name,
    COUNT(a.attendance_id) AS total_days_recorded
FROM employees e
LEFT JOIN attendance a
ON e.employee_id = a.employee_id
GROUP BY e.employee_id;

#LEAVE REGISTER

CREATE TABLE leave_requests (
    leave_id INT AUTO_INCREMENT PRIMARY KEY,
    employee_id INT,
    leave_type VARCHAR(50),
    start_date DATE,
    end_date DATE,
    reason TEXT,
    status ENUM('Pending', 'Approved', 'Rejected') DEFAULT 'Pending',

    FOREIGN KEY (employee_id)
    REFERENCES employees(employee_id)
    ON DELETE CASCADE
);
#SAMPLE
INSERT INTO leave_requests (employee_id, leave_type, start_date, end_date, reason, status)
VALUES
(1, 'Annual', '2025-08-10', '2025-08-15', 'Family vacation', 'Approved'),
(2, 'Sick', '2025-08-12', '2025-08-13', 'Medical issues', 'Pending'),
(3, 'Emergency', '2025-08-14', '2025-08-14', 'Personal emergency', 'Rejected');

#VIEWING
SELECT * FROM leave_requests;

#INCLUDING EMPLOYEE DETAILS
SELECT 
    e.full_name,
    e.role,
    l.leave_type,
    l.start_date,
    l.end_date,
    l.status
FROM leave_requests l
JOIN employees e
ON l.employee_id = e.employee_id;

#PENING LEAVE REQUESTS
SELECT 
    e.full_name,
    l.leave_type,
    l.start_date,
    l.end_date
FROM leave_requests l
JOIN employees e
ON l.employee_id = e.employee_id
WHERE l.status = 'Pending';

#Automated Contracting Status of employees
DELIMITER //

CREATE TRIGGER after_employee_update
BEFORE UPDATE ON employees
FOR EACH ROW
BEGIN
    IF NEW.termination_date IS NOT NULL THEN
        SET NEW.contract_status = 'Terminated';
    END IF;
END//

DELIMITER ;

#DIALY ATTENDANCE AUMOATED TO ABSENT IF NOT RECORDED DAILY
DELIMITER //

CREATE TRIGGER mark_absent_default
BEFORE INSERT ON attendance
FOR EACH ROW
BEGIN
    IF NEW.status IS NULL THEN
        SET NEW.status = 'Absent';
    END IF;
END//

DELIMITER ;

#PREVENTION OF DUPLICATE ATTENDANCE DAILY
DELIMITER //

CREATE TRIGGER prevent_duplicate_attendance
BEFORE INSERT ON attendance
FOR EACH ROW
BEGIN
    IF EXISTS (
        SELECT 1 FROM attendance
        WHERE employee_id = NEW.employee_id
        AND attendance_date = NEW.attendance_date
    ) THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Attendance already recorded for this employee today';
    END IF;
END//

DELIMITER ;

#AUTO UPDATE OF LEAVE STATUS UPON END DATES
DELIMITER //

CREATE TRIGGER auto_complete_leave
BEFORE UPDATE ON leave_requests
FOR EACH ROW
BEGIN
    IF NEW.end_date < CURDATE() THEN
        SET NEW.status = 'Completed';
    END IF;
END//

DELIMITER ;
#CHECKING AVAILABLE TRIGGERS
SHOW TRIGGERS;

#EMPLOYEE SUMMARY DASHBOARD
CREATE VIEW vw_employee_summary AS
SELECT 
    employee_id,
    full_name,
    role,
    workstation,
    phone,
    contract_status
FROM employees;
#TO VIEW THE ABOVE
SELECT * FROM vw_employee_summary;
#view attendance dashboad
CREATE VIEW vw_attendance_report AS
SELECT 
    e.full_name,
    e.role,
    a.attendance_date,
    a.status,
    a.check_in,
    a.check_out
FROM attendance a
JOIN employees e
ON a.employee_id = e.employee_id;

#view absentee dashboard
CREATE VIEW vw_absentees AS
SELECT 
    e.full_name,
    e.phone,
    a.attendance_date
FROM attendance a
JOIN employees e
ON a.employee_id = e.employee_id
WHERE a.status = 'Absent';

#view leave dashboard
CREATE VIEW vw_leave_dashboard AS
SELECT 
    e.full_name,
    e.role,
    l.leave_type,
    l.start_date,
    l.end_date,
    l.status
FROM leave_requests l
JOIN employees e
ON l.employee_id = e.employee_id;

#view pending leave request
CREATE VIEW vw_pending_leaves AS
SELECT 
    e.full_name,
    l.leave_type,
    l.start_date,
    l.end_date,
    l.reason
FROM leave_requests l
JOIN employees e
ON l.employee_id = e.employee_id
WHERE l.status = 'Pending';

#view employee performance snapshot
CREATE VIEW vw_employee_activity AS
SELECT 
    e.employee_id,
    e.full_name,
    COUNT(a.attendance_id) AS total_attendance_days
FROM employees e
LEFT JOIN attendance a
ON e.employee_id = a.employee_id
GROUP BY e.employee_id, e.full_name;

SELECT * FROM vw_employee_summary;
SELECT * FROM vw_attendance_report;
SELECT * FROM vw_leave_dashboard;

CREATE TABLE users (
    user_id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) UNIQUE NOT NULL,
    password VARCHAR(255) NOT NULL,
    role VARCHAR(50) DEFAULT 'HR_ADMIN'
);

INSERT INTO users (username, password, role)
VALUES ('MorsanHr', '@pAULWEKESA1996#', 'TEAM_LEADWR');

SET SQL_SAFE_UPDATES = 0;
DELETE FROM users;

INSERT INTO users (username, password)
VALUES ('MorsanHr', '@pAULWEKESA1996#');
