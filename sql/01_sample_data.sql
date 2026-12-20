-- =====================================================================
-- 01_sample_data.sql
-- Select GymDB in SSMS and run this script.
-- Run the Django migrations first (python manage.py migrate) so the
-- tables exist. This script inserts data into empty tables.
-- To reload the data, clear the tables first (the DELETE lines below).
-- =====================================================================
USE GymDB;
GO

-- Clear old data (respect FK order: Payment -> Member -> Trainer/Membership)
-- DELETE FROM Payment; DELETE FROM Member; DELETE FROM Trainer; DELETE FROM Membership;
-- GO

-- ---------------- Membership ----------------
-- Platinum (id 4) has no members: this shows up in the RIGHT/FULL JOIN examples
SET IDENTITY_INSERT Membership ON;
INSERT INTO Membership (membership_id, plan_name, duration, price) VALUES
 (1, 'Basic',    1,  1500.00),
 (2, 'Silver',   3,  4000.00),
 (3, 'Gold',     6,  7500.00),
 (4, 'Platinum', 12, 13000.00);
SET IDENTITY_INSERT Membership OFF;
GO

-- ---------------- Trainer ----------------
-- Usman Ali (id 3) has no members: this shows up in the FULL/LEFT JOIN examples
SET IDENTITY_INSERT Trainer ON;
INSERT INTO Trainer (trainer_id, trainer_name, phone, specialization) VALUES
 (1, 'Ali Raza',   '03001234567', 'Weight Training'),
 (2, 'Sara Ahmed', '03012345678', 'Yoga'),
 (3, 'Usman Ali',  '03023456789', 'Cardio');
SET IDENTITY_INSERT Trainer OFF;
GO

-- ---------------- Member ----------------
-- Zain Khan (id 5) has not paid yet: this shows up in the LEFT JOIN / ANTI JOIN examples
SET IDENTITY_INSERT Member ON;
INSERT INTO Member (member_id, member_name, father_name, gender, age, phone, address, membership_id, trainer_id) VALUES
 (1, 'Ahmed Khan',    'Khan Sahib',    'Male',   25, '03219876543', 'Lahore',     3, 1),
 (2, 'Bilal Hussain', 'Hussain Sahib', 'Male',   30, '03001112222', 'Karachi',    2, 1),
 (3, 'Ayesha Noor',   'Noor Sahib',    'Female', 22, '03334445555', 'Islamabad',  2, 2),
 (4, 'Hina Malik',    'Malik Sahib',   'Female', 28, '03215556666', 'Faisalabad', 1, 2),
 (5, 'Zain Khan',     'Khan Sahib 2',  'Male',   19, '03127778888', 'Lahore',     1, 1);
SET IDENTITY_INSERT Member OFF;
GO

-- ---------------- Payment ----------------
SET IDENTITY_INSERT Payment ON;
INSERT INTO Payment (payment_id, member_id, payment_date, amount, payment_method) VALUES
 (1, 1, '2026-01-05', 7500.00, 'Card'),
 (2, 1, '2026-07-05', 7500.00, 'Online'),
 (3, 2, '2026-02-10', 4000.00, 'Cash'),
 (4, 3, '2026-03-15', 4000.00, 'Bank Transfer'),
 (5, 4, '2026-03-20', 1500.00, 'Cash'),
 (6, 2, '2026-06-01', 1000.00, 'Cash');
SET IDENTITY_INSERT Payment OFF;
GO

-- Check: row count per table
SELECT 'Membership' AS table_name, COUNT(*) AS total_rows FROM Membership
UNION ALL SELECT 'Trainer', COUNT(*) FROM Trainer
UNION ALL SELECT 'Member', COUNT(*) FROM Member
UNION ALL SELECT 'Payment', COUNT(*) FROM Payment;
GO
