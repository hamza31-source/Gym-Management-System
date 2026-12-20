-- =====================================================================
-- 03_aggregates_and_clauses.sql
-- Aggregate functions, WHERE, GROUP BY, HAVING, ORDER BY,
-- SUM with GROUP BY, and the order of actions.
-- Run 01_sample_data.sql first.
-- =====================================================================
USE GymDB;
GO

-- ---------------- SUM / AVG / MIN / MAX / COUNT / COUNT(DISTINCT) ----------------
SELECT SUM(amount)                AS total_payments,     -- SUM: total of all payments
       AVG(amount)                AS average_payment,    -- AVG: average payment
       MIN(amount)                AS lowest_payment,     -- MIN: lowest payment
       MAX(amount)                AS highest_payment,    -- MAX: highest payment
       COUNT(*)                   AS payment_rows,       -- COUNT: number of payments
       COUNT(DISTINCT member_id)  AS unique_members      -- COUNT(DISTINCT): unique paying members
FROM Payment;

-- COUNT: total members (Member table)
SELECT COUNT(*) AS total_members FROM Member;

-- ---------------- WHERE ----------------
-- Only payments above 2,000
SELECT payment_id, member_id, amount
FROM Payment
WHERE amount > 2000;

-- ---------------- GROUP BY + SUM ----------------
-- Total payment per member (SUM with GROUP BY)
SELECT m.member_name,
       SUM(p.amount) AS total_paid,
       COUNT(p.payment_id) AS payment_count
FROM Member AS m
LEFT JOIN Payment AS p ON m.member_id = p.member_id
GROUP BY m.member_name
ORDER BY total_paid DESC;

-- Total amount per payment method
SELECT payment_method, SUM(amount) AS total_amount, AVG(amount) AS avg_amount
FROM Payment
GROUP BY payment_method;

-- ---------------- HAVING ----------------
-- Members whose total payments exceed 5,000 (HAVING filters after grouping)
SELECT member_id, SUM(amount) AS total_paid
FROM Payment
GROUP BY member_id
HAVING SUM(amount) > 5000;

-- Trainers with more than one member
SELECT t.trainer_name, COUNT(m.member_id) AS member_count
FROM Trainer AS t
INNER JOIN Member AS m ON t.trainer_id = m.trainer_id
GROUP BY t.trainer_name
HAVING COUNT(m.member_id) > 1;

-- ---------------- ORDER BY ----------------
SELECT plan_name, price
FROM Membership
ORDER BY price DESC, plan_name ASC;

-- ---------------- Order of Actions (logical query processing) ----------------
-- Although a query is written as SELECT ... FROM ..., SQL Server processes it in this order:
--   1. FROM / JOIN       : the tables are combined
--   2. WHERE             : rows are filtered (before grouping, so aliases cannot be used here)
--   3. GROUP BY          : rows are grouped
--   4. HAVING            : groups are filtered (aggregates are used here)
--   5. SELECT            : columns and aliases are produced
--   6. ORDER BY          : the final result is sorted (aliases can be used here)
--
-- Example: the alias "total_paid" cannot be used in WHERE, but it can be used in HAVING and ORDER BY.
SELECT member_id, SUM(amount) AS total_paid
FROM Payment
WHERE payment_date >= '2026-01-01'
GROUP BY member_id
HAVING SUM(amount) >= 1000
ORDER BY total_paid DESC;
