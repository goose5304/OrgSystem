-- CMSC 127 - Project Queries

-- Create user & grant access 
CREATE OR REPLACE USER 'admin' IDENTIFIED BY 'admin';
CREATE DATABASE IF NOT EXISTS 127proj;
USE '127proj';


CREATE OR REPLACE USER 'm1' IDENTIFIED BY 'daphne';
CREATE VIEW m1_fees AS SELECT * FROM member WHERE student_id = 0;		-- initialize as empty view
GRANT SELECT ON 127proj.m1_fees TO 'm1';

-- Create user m1 and grant view access
CREATE OR REPLACE USER 'm1'@'localhost' IDENTIFIED BY 'daphne';
CREATE VIEW m1_fees AS SELECT * FROM member WHERE student_id = 0;
GRANT SELECT ON 127proj.m1_fees TO 'm1'@'localhost';

-- Create user m2 and grant view access
CREATE OR REPLACE USER 'm2'@'localhost' IDENTIFIED BY 'uno';
CREATE VIEW m2_fees AS SELECT * FROM member WHERE student_id = 0;
GRANT SELECT ON 127proj.m2_fees TO 'm2'@'localhost';

-- Create user m3 and grant view access
CREATE OR REPLACE USER 'm3'@'localhost' IDENTIFIED BY 'dylan';
CREATE VIEW m3_fees AS SELECT * FROM member WHERE student_id = 0;

GRANT ALL ON 127proj.* TO 'admin';

-- Tables ------------------------------------------------------------------------------------------------
-- Drop the tables for revision
DROP TABLE IF EXISTS fee;
DROP TABLE IF EXISTS serves;
DROP TABLE IF EXISTS member;
DROP TABLE IF EXISTS org;

-- Member Table
CREATE TABLE IF NOT EXISTS member (
	student_id INT(9) PRIMARY KEY,
	fname VARCHAR(20) NOT NULL,
	minit VARCHAR(2), 
	lname VARCHAR(20) NOT NULL, 
	suffix VARCHAR(5),
	gender VARCHAR(5),
	degprog VARCHAR(100) NOT NULL
);

-- Org Table
CREATE TABLE IF NOT EXISTS org (
	org_id INT(3) AUTO_INCREMENT PRIMARY KEY,
	type VARCHAR(10),
	name VARCHAR(50) NOT NULL,	
	active_members INT(4) NOT NULL,
	total_members INT(4) NOT NULL
);

-- Fee Table
CREATE TABLE IF NOT EXISTS fee (
    bill_num INT(4) AUTO_INCREMENT PRIMARY KEY,
    student_id INT(9) NOT NULL,
    org_id INT(3) NOT NULL,
    ay VARCHAR(5) NOT NULL,  -- Added academic year field (format: yy-yy)
    sem INT(1) NOT NULL,
    transaction_date DATE NOT NULL,
    due_date DATE NOT NULL,
    date_of_payment DATE,
    status VARCHAR(6) NOT NULL,
    amount DECIMAL(10,2) NOT NULL,
    purpose VARCHAR(15) NOT NULL,
    CONSTRAINT fee_org_org_id FOREIGN KEY(org_id) REFERENCES org(org_id),
    CONSTRAINT fee_member_student_id FOREIGN KEY(student_id) REFERENCES member(student_id)
);

-- Serves Table
CREATE TABLE IF NOT EXISTS serves (
	mem_id INT(4) AUTO_INCREMENT,
	student_id INT(9),
	org_id INT(3),
	ay VARCHAR(5) DEFAULT NULL,
	semester INT(1) DEFAULT NULL,
	committee VARCHAR(25) DEFAULT NULL,
	batch INT(4), -- 
	status VARCHAR(10),
	role VARCHAR(25),
	graduation_date DATE DEFAULT NULL,
	PRIMARY KEY(mem_id, student_id, org_id, ay, semester, committee, batch, status), 
	CONSTRAINT serves_member_student_id FOREIGN KEY (student_id) REFERENCES member(student_id),
	CONSTRAINT serves_org_org_id FOREIGN KEY (org_id) REFERENCES org(org_id)
);


-- Sample Queries: -------------------------------------------------------------------------------------


INSERT INTO org (`type`, `name`, `active_members`, `total_members`) VALUES
('Academic', 'Math', 10, 18);
INSERT INTO `org` (`type`, `name`, `active_members`, `total_members`) VALUES
('Music', 'Angat', 45, 50);

-- Triggers ---------------------------------------------------------------------------------------------
DELIMITER //
CREATE TRIGGER isMember BEFORE INSERT ON fee FOR EACH ROW BEGIN
IF NOT EXISTS (SELECT 1 FROM serves WHERE (student_id = NEW.student_id AND org_id = NEW.org_id))
THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Invalid input. Check org_ig or student_id';

END IF;
END//

DELIMITER ;

-- Insert Fees (corrected dates)
-- INSERT INTO `fee`(`transaction_date`, `sem`, `status`,`due_date`,`amount`,`purpose`,`org_id`,`student_id`) VALUES ('2025-01-01', '2', 'paid', ADDDATE(transaction_date, 14), 50.00, 'Form 5', 2, 202366244);
-- INSERT INTO `fee`(`transaction_date`, `sem`, `status`,`due_date`,`amount`,`purpose`,`org_id`,`student_id`) VALUES ('2023-09-04', '1', 'unpaid', ADDDATE(transaction_date, 14), 50.00, 'Form 5', 2, 202366244);
-- INSERT INTO `fee`(`transaction_date`, `sem`, `status`,`due_date`,`amount`,`purpose`,`org_id`,`student_id`) VALUES ('2023-03-013', '2', 'unpaid', ADDDATE(transaction_date, 14), 50.00, 'Form 5', 1, 202312345);
-- INSERT INTO `fee`(`transaction_date`, `sem`, `status`,`due_date`,`amount`,`purpose`,`org_id`,`student_id`) VALUES ('2023-03-013', '2', 'unpaid', ADDDATE(transaction_date, 14), 50.00, 'Form 5', 1, 202367890);
-- INSERT INTO `fee`(`transaction_date`, `sem`, `status`,`due_date`,`amount`,`purpose`,`org_id`,`student_id`) VALUES ('2023-03-013', '2', 'unpaid', ADDDATE(transaction_date, 14), 1500.00, 'Laboratory', 1, 202367890);
-- INSERT INTO `fee`(`transaction_date`, `sem`, `status`,`due_date`,`amount`,`purpose`,`org_id`,`student_id`) VALUES ('2025-04-27', '2', 'unpaid', ADDDATE(transaction_date, 14), 100.00, 'Library', 2, 202366244);



-- Sample Reports --------------------------------------------------------------------------------------------------------------------------

-- -- Number of Students per Degree Program
-- SELECT degprog, COUNT(student_id) "Number of Students" 
-- FROM member
-- GROUP BY degprog;

-- -- Percentage of Student per Degree Program
-- SELECT degprog, (COUNT(student_id)/(SELECT count(student_id) from member))*100 "Percentage of Students" 
-- FROM member
-- GROUP BY degprog;

-- -- Percentage of Active Members per org
-- SELECT org_id, name, (active_members/total_members)*100 "Percentage of Active Members"
-- FROM org
-- GROUP BY org_id;

-- -- List all students with their org
-- SELECT m.student_id, m.fname, m.minit, m.lname, m.suffix, m.gender, m.degprog, o.name "org_name"
-- FROM member m
-- LEFT JOIN serves s ON m.student_id = s.student_id
-- LEFT JOIN org o ON s.org_id = o.org_id;

-- -- Percentage of the students per org
-- SELECT o.name "org_name",
-- (COUNT(m.student_id)/(SELECT count(student_id) from member))*100 "Percentage of Students"
-- FROM member m
-- LEFT JOIN serves s ON m.student_id = s.student_id
-- LEFT JOIN org o ON s.org_id = o.org_id
-- GROUP BY o.name;


-- Reference/s used:
-- https://stackoverflow.com/questions/217945/can-i-have-multiple-primary-keys-in-a-single-table