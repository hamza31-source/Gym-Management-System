-- =====================================================================
-- 00_create_database.sql
-- Run this once in SSMS, before "python manage.py migrate".
-- Django migrations create the tables; this script only creates the empty database.
-- =====================================================================
IF DB_ID('GymDB') IS NULL
    CREATE DATABASE GymDB;
GO
