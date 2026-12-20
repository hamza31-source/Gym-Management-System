-- =====================================================================
-- 02_join_practice.sql : 19 JOIN concepts (SQL Server / SSMS)
-- Run 01_sample_data.sql first. Run each query on its own.
--
-- Note: SQL Server does not support NATURAL JOIN directly (see #19).
--       SEMI and ANTI JOINs are written with EXISTS and NOT EXISTS.
-- =====================================================================
USE GymDB;
GO

-- ---------------------------------------------------------------------
-- 1. INNER JOIN
--    Returns only the rows that have a match in BOTH tables.
-- ---------------------------------------------------------------------
SELECT m.member_name, ms.plan_name
FROM Member AS m
INNER JOIN Membership AS ms ON m.membership_id = ms.membership_id;

-- ---------------------------------------------------------------------
-- 2. LEFT JOIN
--    All rows from the left table. Where there is no match on the right, the
--    right-side columns are NULL. Zain Khan (no payment) appears with NULL.
-- ---------------------------------------------------------------------
SELECT m.member_name, p.amount
FROM Member AS m
LEFT JOIN Payment AS p ON m.member_id = p.member_id;

-- ---------------------------------------------------------------------
-- 3. RIGHT JOIN
--    All rows from the right table (Membership). Platinum has no member, so the member column is NULL.
-- ---------------------------------------------------------------------
SELECT ms.plan_name, m.member_name
FROM Member AS m
RIGHT JOIN Membership AS ms ON m.membership_id = ms.membership_id;

-- ---------------------------------------------------------------------
-- 4. FULL JOIN
--    All rows from both tables. Unmatched rows on either side get NULLs.
-- ---------------------------------------------------------------------
SELECT ms.plan_name, m.member_name
FROM Membership AS ms
FULL JOIN Member AS m ON ms.membership_id = m.membership_id;

-- ---------------------------------------------------------------------
-- 5. CROSS JOIN
--    Every membership combined with every trainer (4 x 3 = 12 rows).
-- ---------------------------------------------------------------------
SELECT ms.plan_name, t.trainer_name
FROM Membership AS ms
CROSS JOIN Trainer AS t;

-- ---------------------------------------------------------------------
-- 6. SELF JOIN
--    One table joined to itself, using two aliases (m1, m2).
--    Pairs of members who share the same trainer (each pair listed once).
-- ---------------------------------------------------------------------
SELECT m1.member_name AS member_1, m2.member_name AS member_2, m1.trainer_id
FROM Member AS m1
INNER JOIN Member AS m2
    ON m1.trainer_id = m2.trainer_id
   AND m1.member_id < m2.member_id;

-- ---------------------------------------------------------------------
-- 7. NON-EQUI SELF JOIN
--    A self join where the condition is '>' or '<' instead of '='.
--    Pairs of membership plans where one plan costs more than the other.
-- ---------------------------------------------------------------------
SELECT cheap.plan_name AS cheaper_plan,
       costly.plan_name AS costlier_plan,
       costly.price - cheap.price AS price_difference
FROM Membership AS cheap
INNER JOIN Membership AS costly
    ON costly.price > cheap.price;

-- ---------------------------------------------------------------------
-- 8. MULTIPLE JOIN (JOIN + JOIN)
--    Payment -> Member -> Trainer: three tables, both INNER JOINs.
-- ---------------------------------------------------------------------
SELECT p.payment_id, m.member_name, t.trainer_name, p.amount
FROM Payment AS p
INNER JOIN Member AS m  ON p.member_id = m.member_id
INNER JOIN Trainer AS t ON m.trainer_id = t.trainer_id;

-- ---------------------------------------------------------------------
-- 9. MULTIPLE JOIN (JOIN + LEFT JOIN)
--    Member -> Membership (INNER), then Payment (LEFT).
--    Zain Khan's payment column is NULL.
-- ---------------------------------------------------------------------
SELECT m.member_name, ms.plan_name, p.payment_id, p.amount
FROM Member AS m
INNER JOIN Membership AS ms ON m.membership_id = ms.membership_id
LEFT JOIN Payment AS p      ON m.member_id = p.member_id;

-- ---------------------------------------------------------------------
-- 10. MULTIPLE JOIN (LEFT + LEFT)
--     Trainer -> Member -> Payment, both LEFT JOINs.
--     Usman Ali (no members) still appears.
-- ---------------------------------------------------------------------
SELECT t.trainer_name, m.member_name, p.amount
FROM Trainer AS t
LEFT JOIN Member AS m  ON t.trainer_id = m.trainer_id
LEFT JOIN Payment AS p ON m.member_id = p.member_id;

-- ---------------------------------------------------------------------
-- 11. SEMI JOIN
--     Members who have made at least one payment.
--     Returns only the left table's (Member) columns; no duplicates.
--     Written with EXISTS in SQL Server.
-- ---------------------------------------------------------------------
SELECT m.member_id, m.member_name
FROM Member AS m
WHERE EXISTS (
    SELECT 1 FROM Payment AS p WHERE p.member_id = m.member_id
);

-- ---------------------------------------------------------------------
-- 12. LEFT SEMI JOIN
--     Rows from the left table (Trainer) that have a match in the right table (Member).
--     Output: Trainer columns only.
-- ---------------------------------------------------------------------
SELECT t.trainer_id, t.trainer_name
FROM Trainer AS t
WHERE EXISTS (
    SELECT 1 FROM Member AS m WHERE m.trainer_id = t.trainer_id
);

-- ---------------------------------------------------------------------
-- 13. RIGHT SEMI JOIN
--     Rows from the right table (Member) that have a match in the left table (Trainer).
--     Example: members whose trainer teaches Yoga.
--     Output: Member columns only.
-- ---------------------------------------------------------------------
SELECT m.member_id, m.member_name
FROM Member AS m
WHERE EXISTS (
    SELECT 1 FROM Trainer AS t
    WHERE t.trainer_id = m.trainer_id
      AND t.specialization = 'Yoga'
);

-- ---------------------------------------------------------------------
-- 14. LEFT OUTER JOIN
--     Same as LEFT JOIN; the word OUTER is optional.
-- ---------------------------------------------------------------------
SELECT m.member_name, p.amount
FROM Member AS m
LEFT OUTER JOIN Payment AS p ON m.member_id = p.member_id;

-- ---------------------------------------------------------------------
-- 15. RIGHT OUTER JOIN
--     Same as RIGHT JOIN; the word OUTER is optional.
-- ---------------------------------------------------------------------
SELECT ms.plan_name, m.member_name
FROM Member AS m
RIGHT OUTER JOIN Membership AS ms ON m.membership_id = ms.membership_id;

-- ---------------------------------------------------------------------
-- 16. FULL OUTER JOIN
--     Same as FULL JOIN; the word OUTER is optional. Shows unmatched rows from both sides.
--     Usman Ali (trainer with no members) appears.
-- ---------------------------------------------------------------------
SELECT t.trainer_name, m.member_name
FROM Trainer AS t
FULL OUTER JOIN Member AS m ON t.trainer_id = m.trainer_id;

-- ---------------------------------------------------------------------
-- 17. THETA JOIN
--     The join condition can use any comparison (>=, <, BETWEEN...), not just '='.
--     Pairs each payment with every plan whose price is less than or equal to the payment amount
--     (the payment covers that plan).
-- ---------------------------------------------------------------------
SELECT p.payment_id, p.amount, ms.plan_name, ms.price
FROM Payment AS p
INNER JOIN Membership AS ms ON p.amount >= ms.price
ORDER BY p.payment_id, ms.price;

-- ---------------------------------------------------------------------
-- 18. ANTI JOIN
--     Members who have NO payments (Zain Khan).
--     Written with NOT EXISTS. A LEFT JOIN ... WHERE payment_id IS NULL gives the same result.
-- ---------------------------------------------------------------------
SELECT m.member_id, m.member_name
FROM Member AS m
WHERE NOT EXISTS (
    SELECT 1 FROM Payment AS p WHERE p.member_id = m.member_id
);

-- Alternative ANTI JOIN (LEFT JOIN + IS NULL):
SELECT m.member_id, m.member_name
FROM Member AS m
LEFT JOIN Payment AS p ON m.member_id = p.member_id
WHERE p.payment_id IS NULL;

-- ---------------------------------------------------------------------
-- 19. NATURAL JOIN (concept)
--     NATURAL JOIN joins automatically on all columns with the same name.
--     SQL Server does not have this keyword. The equivalent is an explicit INNER JOIN
--     on the common column. Member and Payment share member_id.
--     (Note: Member and Membership both have membership_id, so a NATURAL JOIN between
--      them would join on that column too. An explicit ON clause is safer.)
-- ---------------------------------------------------------------------
SELECT p.payment_id, m.member_name, p.amount
FROM Payment AS p
INNER JOIN Member AS m ON p.member_id = m.member_id;
