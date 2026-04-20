-- =====================================================
-- MORSAN HR DATABASE -MASTER SCRIPT
-- =====================================================

-- =====================================================
-- 1. DATABASE SETUP
-- =====================================================
CREATE DATABASE Morsanhr_workforce_db;
USE Morsanhr_workforce_db;
SET FOREIGN_KEY_CHECKS = 0;
SET SQL_SAFE_UPDATES = 0;

-- =====================================================
-- 2. CORE TABLES
-- =====================================================

-- EMPLOYEES TABLE
DROP TABLE IF EXISTS employees;
CREATE TABLE employees (
    employee_id INT AUTO_INCREMENT PRIMARY KEY,
    full_name VARCHAR(150) NOT NULL,
    role VARCHAR(100),
    workstation VARCHAR(150),
    gender ENUM('Male', 'Female', 'Other'),
    id_number VARCHAR(20) UNIQUE,
    kra_pin VARCHAR(20),
    nssf_no VARCHAR(20),
    sha_no VARCHAR(20),
    phone VARCHAR(20),
    email VARCHAR(100),
    bank_account_number VARCHAR(50),
    bank_name VARCHAR(100),
    bank_code VARCHAR(20),
    branch_name VARCHAR(100),
    branch_code VARCHAR(20),
    hire_date DATE,
    termination_date DATE,
    salary DECIMAL(10,2),
    status VARCHAR(20) DEFAULT 'Active',
    department VARCHAR(100),
    county VARCHAR(50) DEFAULT 'Bungoma',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

-- ATTENDANCE TABLE
DROP TABLE IF EXISTS attendance;
CREATE TABLE attendance (
    attendance_id INT AUTO_INCREMENT PRIMARY KEY,
    employee_id INT NOT NULL,
    attendance_date DATE NOT NULL,
    status ENUM('Present', 'Absent', 'Late', 'Half Day') DEFAULT 'Present',
    check_in TIME DEFAULT '08:00:00',
    check_out TIME DEFAULT '17:00:00',
    reason TEXT,
    UNIQUE KEY unique_attendance (employee_id, attendance_date),
    FOREIGN KEY (employee_id) REFERENCES employees(employee_id) ON DELETE CASCADE
);

-- LEAVE REQUESTS TABLE
DROP TABLE IF EXISTS leave_requests;
CREATE TABLE leave_requests (
    leave_id INT AUTO_INCREMENT PRIMARY KEY,
    employee_id INT,
    leave_type VARCHAR(50),
    start_date DATE,
    end_date DATE,
    reason TEXT,
    status ENUM('Pending', 'Approved', 'Rejected', 'Completed') DEFAULT 'Pending',
    applied_date DATE,
    reviewed_date DATE,
    FOREIGN KEY (employee_id) REFERENCES employees(employee_id) ON DELETE CASCADE
);

-- USERS TABLE
DROP TABLE IF EXISTS users;
CREATE TABLE users (
    user_id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) UNIQUE NOT NULL,
    password VARCHAR(255) NOT NULL,
    full_name VARCHAR(100),
    email VARCHAR(100),
    role VARCHAR(50) DEFAULT 'Field Officer',
    user_type VARCHAR(20) DEFAULT 'county_admin',
    county VARCHAR(50),
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- =====================================================
-- 3. NEW FEATURE TABLES
-- =====================================================

-- COUNTIES REFERENCE TABLE
CREATE TABLE IF NOT EXISTS counties (
    county_id INT AUTO_INCREMENT PRIMARY KEY,
    county_name VARCHAR(50) UNIQUE,
    code VARCHAR(10),
    is_active BOOLEAN DEFAULT TRUE
);

-- RELIEVERS TABLE
DROP TABLE IF EXISTS relievers;
CREATE TABLE relievers (
    reliever_id INT AUTO_INCREMENT PRIMARY KEY,
    full_name VARCHAR(100) NOT NULL,
    id_number VARCHAR(50) UNIQUE,
    phone VARCHAR(20),
    email VARCHAR(100),
    role VARCHAR(100),
    county VARCHAR(50),
    compensation_rate DECIMAL(10,2) DEFAULT 0,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ATTENDANCE RELIEVERS TABLE
DROP TABLE IF EXISTS attendance_relievers;
CREATE TABLE attendance_relievers (
    id INT AUTO_INCREMENT PRIMARY KEY,
    attendance_id INT,
    reliever_id INT,
    employee_id INT,
    relief_date DATE,
    days_relieved INT DEFAULT 1,
    compensation_amount DECIMAL(12,2),
    reason VARCHAR(255),
    notes TEXT,
    FOREIGN KEY (reliever_id) REFERENCES relievers(reliever_id),
    FOREIGN KEY (employee_id) REFERENCES employees(employee_id)
);

-- RIDER KM TRACKING TABLE
DROP TABLE IF EXISTS rider_km_tracking;
CREATE TABLE rider_km_tracking (
    tracking_id INT AUTO_INCREMENT PRIMARY KEY,
    employee_id INT,
    tracking_date DATE,
    kilometers_covered DECIMAL(10,2),
    amount_earned DECIMAL(12,2),
    route VARCHAR(100),
    FOREIGN KEY (employee_id) REFERENCES employees(employee_id)
);

-- DISCIPLINE CASES TABLE
DROP TABLE IF EXISTS discipline_cases;
CREATE TABLE discipline_cases (
    case_id INT AUTO_INCREMENT PRIMARY KEY,
    employee_id INT,
    case_type VARCHAR(50),
    severity ENUM('Low', 'Medium', 'High', 'Critical'),
    stage ENUM('Verbal Warning', 'Written Warning', 'Final Warning', 'Suspension', 'Termination'),
    description TEXT,
    action_taken TEXT,
    hearing_date DATE,
    decision_date DATE,
    status ENUM('Open', 'Closed', 'Under Review') DEFAULT 'Open',
    created_by INT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (employee_id) REFERENCES employees(employee_id)
);

-- PAYROLL SUMMARY TABLE
DROP TABLE IF EXISTS payroll_summary;
CREATE TABLE payroll_summary (
    payroll_id INT AUTO_INCREMENT PRIMARY KEY,
    employee_id INT NOT NULL,
    payroll_month DATE,
    gross_salary DECIMAL(12,2),
    basic_salary DECIMAL(12,2),
    allowances DECIMAL(12,2),
    sha DECIMAL(12,2),
    nssf DECIMAL(12,2),
    housing_levy DECIMAL(12,2),
    paye DECIMAL(12,2),
    total_deductions DECIMAL(12,2),
    net_salary DECIMAL(12,2),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (employee_id) REFERENCES employees(employee_id)
);

-- =====================================================
-- 4. INSERT DEFAULT DATA
-- =====================================================

-- Insert Counties
INSERT IGNORE INTO counties (county_name, code) VALUES 
('Bungoma', 'BGM'),
('Uasin Gishu', 'UGS'),
('Mombasa', 'MSA'),
('Nairobi', 'NBO'),
('Kisumu', 'KSM'),
('Homabay', 'HBY');

INSERT IGNORE INTO counties (county_name, code, is_active) 
VALUES ('Kisumu', 'KSM', 1);
SELECT * FROM counties;

-- Insert Users (Passwords: Admin@123 for admin, Abcd1234 for others)
INSERT INTO users (username, password, full_name, email, role, user_type, county, is_active) 
VALUES 
('admin', '8c6976e5b5410415bde908bd4dee15dfb167a9c873fc4bb8a81f6f2ab448a918', 'System Administrator', 'admin@morsanhr.co.ke', 'Super Admin', 'super_admin', NULL, 1),
('paul.wekesa', 'a2b5c7e8f9d1a3b5c7e9f1a3b5c7e9f1a3b5c7e9f1a3b5c7e9f1a3b5c7e9f1', 'Paul Wekesa', 'paul.w@morsanhr.co.ke', 'Field Officer', 'county_admin', 'Bungoma', 1),
('gordon.obiero', 'a2b5c7e8f9d1a3b5c7e9f1a3b5c7e9f1a3b5c7e9f1a3b5c7e9f1a3b5c7e9f1', 'Gordon Obiero', 'gordon.o@morsanhr.co.ke', 'Field Officer', 'county_admin', 'Uasin Gishu', 1),
('ahmed.mtende', 'a2b5c7e8f9d1a3b5c7e9f1a3b5c7e9f1a3b5c7e9f1a3b5c7e9f1a3b5c7e9f1', 'Ahmed Mtende', 'ahmed.m@morsanhr.co.ke', 'Field Officer', 'county_admin', 'Mombasa', 1),
('daniel.yongo', 'a2b5c7e8f9d1a3b5c7e9f1a3b5c7e9f1a3b5c7e9f1a3b5c7e9f1a3b5c7e9f1', 'Daniel Yongo', 'daniel.y@morsanhr.co.ke', 'Field Officer', 'county_admin', 'Homabay', 1);

-- =====================================================
-- 5. TRIGGERS (Only essential ones)
-- =====================================================

-- Drop existing trigger if exists
DROP TRIGGER IF EXISTS prevent_duplicate_attendance;

-- Prevent duplicate attendance entries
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

-- =====================================================
-- 6. VIEWS FOR REPORTS
-- =====================================================

-- Employee Summary View
CREATE OR REPLACE VIEW vw_employee_summary AS
SELECT 
    employee_id,
    full_name,
    role,
    workstation,
    phone,
    status,
    county
FROM employees;

-- Attendance Report View
CREATE OR REPLACE VIEW vw_attendance_report AS
SELECT 
    e.full_name,
    e.role,
    e.county,
    a.attendance_date,
    a.status,
    a.check_in,
    a.check_out
FROM attendance a
JOIN employees e ON a.employee_id = e.employee_id
ORDER BY a.attendance_date DESC;

-- Leave Dashboard View
CREATE OR REPLACE VIEW vw_leave_dashboard AS
SELECT 
    e.full_name,
    e.role,
    e.county,
    l.leave_type,
    l.start_date,
    l.end_date,
    l.status,
    l.applied_date
FROM leave_requests l
JOIN employees e ON l.employee_id = e.employee_id
ORDER BY l.applied_date DESC;

-- Pending Leaves View
CREATE OR REPLACE VIEW vw_pending_leaves AS
SELECT 
    e.full_name,
    e.county,
    l.leave_type,
    l.start_date,
    l.end_date,
    l.reason,
    l.applied_date
FROM leave_requests l
JOIN employees e ON l.employee_id = e.employee_id
WHERE l.status = 'Pending'
ORDER BY l.applied_date ASC;

-- Employee Activity View
CREATE OR REPLACE VIEW vw_employee_activity AS
SELECT 
    e.employee_id,
    e.full_name,
    e.role,
    e.county,
    COUNT(a.attendance_id) AS total_attendance_days,
    SUM(CASE WHEN a.status = 'Present' THEN 1 ELSE 0 END) AS days_present,
    SUM(CASE WHEN a.status = 'Absent' THEN 1 ELSE 0 END) AS days_absent,
    SUM(CASE WHEN a.status = 'Late' THEN 1 ELSE 0 END) AS days_late
FROM employees e
LEFT JOIN attendance a ON e.employee_id = a.employee_id
GROUP BY e.employee_id, e.full_name, e.role, e.county;

-- Payroll Summary View
CREATE OR REPLACE VIEW payroll_summary AS
SELECT
    e.employee_id,
    e.full_name,
    TRIM(e.role) AS role,
    e.county,
    COALESCE(e.salary, 0) AS salary,
    COALESCE(a.days_present, 0) AS days_present,
    CASE
        WHEN TRIM(e.role) IN ('Server', 'Tapper')
        THEN COALESCE(a.days_present, 0) * 450
        WHEN TRIM(e.role) IN ('Rider', 'Delivery')
        THEN COALESCE(r.total_km, 0) * 45
        ELSE COALESCE(e.salary, 0)
    END AS gross_salary,
    CASE
        WHEN TRIM(e.role) IN ('Server', 'Tapper')
        THEN 300
        ELSE COALESCE(e.salary, 0) * 0.0275
    END AS sha,
    CASE
        WHEN TRIM(e.role) IN ('Server', 'Tapper', 'Waiter', 'Bartender')
        THEN (COALESCE(a.days_present, 0) * 450) * 0.06
        WHEN TRIM(e.role) IN ('Rider', 'Delivery')
        THEN (COALESCE(r.total_km, 0) * 45) * 0.06
        ELSE COALESCE(e.salary, 0) * 0.06
    END AS nssf,
    CASE
        WHEN TRIM(e.role) IN ('Server', 'Tapper', 'Waiter', 'Bartender')
        THEN (COALESCE(a.days_present, 0) * 450) * 0.015
        WHEN TRIM(e.role) IN ('Rider', 'Delivery')
        THEN (COALESCE(r.total_km, 0) * 45) * 0.015
        ELSE COALESCE(e.salary, 0) * 0.015
    END AS housing_levy,
    0 AS payee
FROM employees e
LEFT JOIN (
    SELECT employee_id, COUNT(*) AS days_present
    FROM attendance
    WHERE status = 'Present'
    GROUP BY employee_id
) a ON a.employee_id = e.employee_id
LEFT JOIN (
    SELECT employee_id, SUM(kilometers_covered) AS total_km
    FROM rider_km_tracking
    GROUP BY employee_id
) r ON r.employee_id = e.employee_id;

-- =====================================================
-- 7. VERIFY ALL TABLES
-- =====================================================
SELECT '=== TABLES ===' AS '';
SHOW TABLES;

SELECT '=== EMPLOYEES COLUMNS ===' AS '';
SHOW COLUMNS FROM employees;

SELECT '=== USERS ===' AS '';
SELECT user_id, username, full_name, user_type, county, is_active FROM users;

SELECT '=== COUNTIES ===' AS '';
SELECT * FROM employees;


-- =====================================================
-- 8. RESET SETTINGS
-- =====================================================
SET FOREIGN_KEY_CHECKS = 1;
SET SQL_SAFE_UPDATES = 1;

-- Fix any lowercase status values
SET SQL_SAFE_UPDATES = 0;
UPDATE employees SET status = 'Active' WHERE LOWER(status) = 'active';
UPDATE employees SET status = 'On Leave' WHERE LOWER(status) = 'on leave';
UPDATE employees SET status = 'Terminated' WHERE LOWER(status) = 'terminated';

-- Verify
SELECT DISTINCT status FROM employees;

###### MAJOR PAY UPDATE 

-- =====================================================
-- DYNAMIC DAILY RATE & UNPAID LEAVE SYSTEM
-- Run this complete SQL script
-- =====================================================

USE Morsanhr_workforce_db;

-- =====================================================
-- 1. ADD NEW COLUMNS TO EXISTING TABLES
-- =====================================================

-- Add unpaid tracking to attendance table
ALTER TABLE attendance ADD COLUMN is_unpaid BOOLEAN DEFAULT FALSE;
ALTER TABLE attendance ADD COLUMN unpaid_reason VARCHAR(255);
ALTER TABLE attendance ADD COLUMN daily_deduction_amount DECIMAL(10,2);

-- Add daily rate to employees (for historical tracking)
ALTER TABLE employees ADD COLUMN current_daily_rate DECIMAL(10,2);
ALTER TABLE employees ADD COLUMN is_daily_paid BOOLEAN DEFAULT FALSE;

-- =====================================================
-- 2. CREATE MONTHLY WORKING DAYS TABLE
-- =====================================================

DROP TABLE IF EXISTS monthly_working_days;
CREATE TABLE monthly_working_days (
    id INT PRIMARY KEY AUTO_INCREMENT,
    year INT NOT NULL,
    month INT NOT NULL,
    max_working_days INT NOT NULL,
    calculated_date DATE,
    notes VARCHAR(255),
    UNIQUE KEY unique_month (year, month)
);

-- =====================================================
-- 3. CREATE UNPAID LEAVE DEDUCTIONS TABLE
-- =====================================================

DROP TABLE IF EXISTS unpaid_leave_deductions;
CREATE TABLE unpaid_leave_deductions (
    deduction_id INT PRIMARY KEY AUTO_INCREMENT,
    employee_id INT,
    attendance_id INT,
    deduction_amount DECIMAL(10,2),
    days_deducted INT,
    daily_rate_used DECIMAL(10,2),
    reason VARCHAR(255),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (employee_id) REFERENCES employees(employee_id),
    FOREIGN KEY (attendance_id) REFERENCES attendance(attendance_id)
);

-- =====================================================
-- 4. UPDATE RELIEVERS TABLE WITH DYNAMIC RATE FLAG
-- =====================================================

ALTER TABLE relievers ADD COLUMN use_dynamic_rate BOOLEAN DEFAULT TRUE;
ALTER TABLE relievers ADD COLUMN fixed_rate DECIMAL(10,2) DEFAULT 0;

-- =====================================================
-- 5. STORED PROCEDURE TO CALCULATE MAX WORKING DAYS
-- =====================================================

DELIMITER //

DROP PROCEDURE IF EXISTS calculate_max_working_days//
CREATE PROCEDURE calculate_max_working_days(IN p_year INT, IN p_month INT)
BEGIN
    DECLARE v_max_days INT DEFAULT 0;
    DECLARE v_employee_name VARCHAR(150);
    
    -- Find employee with most Present days in the month
    SELECT 
        e.full_name,
        COUNT(*) as days_count INTO v_employee_name, v_max_days
    FROM attendance a
    JOIN employees e ON a.employee_id = e.employee_id
    WHERE MONTH(a.attendance_date) = p_month
      AND YEAR(a.attendance_date) = p_year
      AND a.status = 'Present'
    GROUP BY a.employee_id, e.full_name
    ORDER BY COUNT(*) DESC
    LIMIT 1;
    
    -- If no attendance records, use default 22 days
    IF v_max_days IS NULL OR v_max_days = 0 THEN
        SET v_max_days = 22;
        SET v_employee_name = 'Default (No attendance records)';
    END IF;
    
    -- Store or update the max working days
    INSERT INTO monthly_working_days (year, month, max_working_days, calculated_date, notes)
    VALUES (p_year, p_month, v_max_days, CURDATE(), CONCAT('Based on: ', v_employee_name))
    ON DUPLICATE KEY UPDATE 
        max_working_days = v_max_days,
        calculated_date = CURDATE(),
        notes = CONCAT('Based on: ', v_employee_name);
    
    SELECT v_max_days as max_working_days, v_employee_name as based_on_employee;
END//

-- =====================================================
-- 6. FUNCTION TO GET DAILY RATE FOR EMPLOYEE
-- =====================================================
DELIMITER //
DROP FUNCTION IF EXISTS get_daily_rate//
CREATE FUNCTION get_daily_rate(p_employee_id INT, p_year INT, p_month INT)
RETURNS DECIMAL(10,2)
DETERMINISTIC
READS SQL DATA
BEGIN
    DECLARE v_monthly_salary DECIMAL(10,2);
    DECLARE v_max_days INT;
    DECLARE v_role VARCHAR(100);
    DECLARE v_daily_rate DECIMAL(10,2);
    
    -- Get employee salary and role
    SELECT salary, role INTO v_monthly_salary, v_role
    FROM employees WHERE employee_id = p_employee_id;
    
    -- For daily paid employees, return fixed rate
    IF v_role IN ('Server', 'Tapper', 'Waiter', 'Bartender') THEN
        RETURN 450;
    END IF;
    
    IF v_role IN ('Rider', 'Delivery') THEN
        RETURN 45;
    END IF;
    
    -- Get max working days for the month
    SELECT max_working_days INTO v_max_days
    FROM monthly_working_days
    WHERE year = p_year AND month = p_month;
    
    IF v_max_days IS NULL OR v_max_days = 0 THEN
        SET v_max_days = 22;
    END IF;
    
    -- Calculate daily rate
    SET v_daily_rate = v_monthly_salary / v_max_days;
    
    RETURN ROUND(v_daily_rate, 2);
END//

-- =====================================================
-- 7. PROCEDURE TO PROCESS UNPAID LEAVE DEDUCTION
-- =====================================================
DELIMITER //
DROP PROCEDURE IF EXISTS process_unpaid_deduction//
CREATE PROCEDURE process_unpaid_deduction(
    IN p_attendance_id INT,
    IN p_employee_id INT,
    IN p_days_absent INT
)
BEGIN
    DECLARE v_daily_rate DECIMAL(10,2);
    DECLARE v_deduction_amount DECIMAL(10,2);
    DECLARE v_year INT;
    DECLARE v_month INT;
    DECLARE v_attendance_date DATE;
    
    -- Get attendance date
    SELECT attendance_date INTO v_attendance_date
    FROM attendance WHERE attendance_id = p_attendance_id;
    
    SET v_year = YEAR(v_attendance_date);
    SET v_month = MONTH(v_attendance_date);
    
    -- Get daily rate
    SET v_daily_rate = get_daily_rate(p_employee_id, v_year, v_month);
    
    -- Calculate deduction
    SET v_deduction_amount = v_daily_rate * p_days_absent;
    
    -- Insert deduction record
    INSERT INTO unpaid_leave_deductions (employee_id, attendance_id, deduction_amount, days_deducted, daily_rate_used)
    VALUES (p_employee_id, p_attendance_id, v_deduction_amount, p_days_absent, v_daily_rate);
    
    -- Update attendance record
    UPDATE attendance 
    SET is_unpaid = TRUE, 
        daily_deduction_amount = v_deduction_amount
    WHERE attendance_id = p_attendance_id;
    
    SELECT v_deduction_amount as deduction_amount, v_daily_rate as daily_rate;
END//

-- =====================================================
-- 8. UPDATED PAYROLL SUMMARY VIEW
-- =====================================================

DROP VIEW IF EXISTS vw_payroll_dynamic//
CREATE VIEW vw_payroll_dynamic AS
SELECT 
    e.employee_id,
    e.full_name,
    e.role,
    e.county,
    e.salary AS monthly_salary,
    COALESCE(mwd.max_working_days, 22) AS max_working_days,
    
    -- Daily rate calculation
    CASE
        WHEN e.role IN ('Server', 'Tapper', 'Waiter', 'Bartender') THEN 450
        WHEN e.role IN ('Rider', 'Delivery') THEN 45
        ELSE e.salary / COALESCE(mwd.max_working_days, 22)
    END AS daily_rate,
    
    -- Days present
    COALESCE(a.days_present, 0) AS days_present,
    
    -- Unpaid days
    COALESCE(ua.unpaid_days, 0) AS unpaid_days,
    COALESCE(ua.total_deduction, 0) AS unpaid_deduction,
    
    -- Gross salary calculation
    CASE
        WHEN e.role IN ('Server', 'Tapper', 'Waiter', 'Bartender') 
        THEN COALESCE(a.days_present, 0) * 450
        
        WHEN e.role IN ('Rider', 'Delivery')
        THEN COALESCE(r.total_km, 0) * 45
        
        ELSE e.salary - COALESCE(ua.total_deduction, 0)
    END AS gross_salary,
    
    -- Standard deductions
    CASE
        WHEN e.role IN ('Server', 'Tapper', 'Waiter', 'Bartender') THEN 300
        ELSE (e.salary - COALESCE(ua.total_deduction, 0)) * 0.0275
    END AS sha,
    
    CASE
        WHEN e.role IN ('Server', 'Tapper', 'Waiter', 'Bartender') 
        THEN (COALESCE(a.days_present, 0) * 450) * 0.06
        WHEN e.role IN ('Rider', 'Delivery')
        THEN (COALESCE(r.total_km, 0) * 45) * 0.06
        ELSE (e.salary - COALESCE(ua.total_deduction, 0)) * 0.06
    END AS nssf,
    
    CASE
        WHEN e.role IN ('Server', 'Tapper', 'Waiter', 'Bartender') 
        THEN (COALESCE(a.days_present, 0) * 450) * 0.015
        WHEN e.role IN ('Rider', 'Delivery')
        THEN (COALESCE(r.total_km, 0) * 45) * 0.015
        ELSE (e.salary - COALESCE(ua.total_deduction, 0)) * 0.015
    END AS housing_levy

FROM employees e
LEFT JOIN (
    SELECT 
        employee_id, 
        COUNT(*) AS days_present
    FROM attendance 
    WHERE status = 'Present'
    GROUP BY employee_id
) a ON a.employee_id = e.employee_id
LEFT JOIN (
    SELECT 
        employee_id, 
        COUNT(*) AS unpaid_days,
        SUM(daily_deduction_amount) AS total_deduction
    FROM attendance 
    WHERE is_unpaid = 1
    GROUP BY employee_id
) ua ON ua.employee_id = e.employee_id
LEFT JOIN (
    SELECT 
        employee_id, 
        SUM(kilometers_covered) AS total_km
    FROM rider_km_tracking
    GROUP BY employee_id
) r ON r.employee_id = e.employee_id
CROSS JOIN (
    SELECT 
        year, month, max_working_days
    FROM monthly_working_days
    WHERE year = YEAR(CURDATE()) AND month = MONTH(CURDATE())
    LIMIT 1
) mwd;

-- =====================================================
-- 9. TRIGGER TO AUTO-CALCULATE DEDUCTION ON ATTENDANCE
-- =====================================================

DELIMITER //

DROP TRIGGER IF EXISTS after_attendance_insert//
CREATE TRIGGER after_attendance_insert
AFTER INSERT ON attendance
FOR EACH ROW
BEGIN
    DECLARE v_role VARCHAR(100);
    DECLARE v_is_unpaid BOOLEAN;
    
    -- Check if this is an unpaid absence for monthly employee
    SELECT role INTO v_role FROM employees WHERE employee_id = NEW.employee_id;
    
    -- If status is 'Absent' and employee is monthly paid (not daily/role)
    IF NEW.status = 'Absent' AND v_role NOT IN ('Server', 'Tapper', 'Waiter', 'Bartender', 'Rider', 'Delivery') THEN
        -- Default to unpaid for now (can be changed via UI)
        UPDATE attendance SET is_unpaid = 1 WHERE attendance_id = NEW.attendance_id;
    END IF;
END//

DELIMITER ;

-- =====================================================
-- 10. VIEW FOR UNPAID LEAVE REPORT
-- =====================================================

DROP VIEW  vw_unpaid_leave_report;
CREATE VIEW vw_unpaid_leave_report AS
SELECT 
    a.attendance_id,
    e.full_name,
    e.role,
    e.county,
    a.attendance_date,
    a.status,
    a.is_unpaid,
    a.unpaid_reason,
    a.daily_deduction_amount,
    ud.daily_rate_used,
    ud.created_at AS deduction_processed_at
FROM attendance a
JOIN employees e ON a.employee_id = e.employee_id
LEFT JOIN unpaid_leave_deductions ud ON a.attendance_id = ud.attendance_id
WHERE a.is_unpaid = 1 OR a.status = 'Absent'
ORDER BY a.attendance_date DESC;

-- =====================================================
-- 11. VERIFY ALL CHANGES
-- =====================================================

SELECT '=== NEW TABLES ===' AS '';
SHOW TABLES LIKE '%working%';
SHOW TABLES LIKE '%unpaid%';

SELECT '=== NEW COLUMNS IN ATTENDANCE ===' AS '';
SHOW COLUMNS FROM attendance LIKE 'is_unpaid';
SHOW COLUMNS FROM attendance LIKE 'unpaid_reason';
SHOW COLUMNS FROM attendance LIKE 'daily_deduction_amount';

SELECT '=== VERIFICATION COMPLETE ===' AS '';
SELECT '✅ Database updated successfully!' AS 'Status';

-- =====================================================
-- 12. INITIAL CALCULATION FOR CURRENT MONTH
-- =====================================================
CALL calculate_max_working_days(YEAR(CURDATE()), MONTH(CURDATE()));

-- =====================================================
-- CREATE THE GET_DAILY_RATE FUNCTION
-- =====================================================

DELIMITER //

DROP FUNCTION IF EXISTS get_daily_rate//

CREATE FUNCTION get_daily_rate(p_employee_id INT, p_year INT, p_month INT)
RETURNS DECIMAL(10,2)
DETERMINISTIC
READS SQL DATA
BEGIN
    DECLARE v_monthly_salary DECIMAL(10,2);
    DECLARE v_max_days INT;
    DECLARE v_role VARCHAR(100);
    DECLARE v_daily_rate DECIMAL(10,2);
    
    -- Get employee salary and role
    SELECT COALESCE(salary, 0), COALESCE(role, '') INTO v_monthly_salary, v_role
    FROM employees WHERE employee_id = p_employee_id;
    
    -- For daily paid employees, return fixed rate
    IF v_role IN ('Server', 'Tapper', 'Waiter', 'Bartender') THEN
        RETURN 450;
    END IF;
    
    IF v_role IN ('Rider', 'Delivery') THEN
        RETURN 45;
    END IF;
    
    -- Get max working days for the month
    SELECT COALESCE(max_working_days, 22) INTO v_max_days
    FROM monthly_working_days
    WHERE year = p_year AND month = p_month;
    
    IF v_max_days IS NULL OR v_max_days = 0 THEN
        SET v_max_days = 22;
    END IF;
    
    -- Calculate daily rate
    IF v_monthly_salary > 0 THEN
        SET v_daily_rate = v_monthly_salary / v_max_days;
    ELSE
        SET v_daily_rate = 0;
    END IF;
    
    RETURN ROUND(v_daily_rate, 2);
END//

DELIMITER ;
DROP TRIGGER IF EXISTS after_attendance_insert;
DROP TRIGGER IF EXISTS before_attendance_insert;


