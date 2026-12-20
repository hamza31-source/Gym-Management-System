# Gym Management System

A simple Gym Management System built with Django and SQL Server (SSMS). It keeps records of gym members, trainers, membership plans and payments.

## Features

- **Home: Gym Registration Form.** One form captures membership, trainer, member and payment details. **Save All Data** writes all four tables in a single transaction (`transaction.atomic()`).
- **CRUD pages** for Membership, Trainer, Member and Payment: list, add, edit and delete.
- **Join Report:** a combined report across Member, Membership, Trainer and Payment, with aggregate stats (SUM, AVG, MIN, MAX, COUNT, COUNT DISTINCT) and a GROUP BY / HAVING summary.
- **Normalization page:** explains 1NF, 2NF and 3NF using this project's tables.
- **Validation:** required fields, positive age, price and amount, phone number format, and valid Foreign Key selection. Django validators and database CHECK constraints both enforce these rules.

## Database

| Table      | Primary Key   | Foreign Keys                                       |
|------------|---------------|----------------------------------------------------|
| Membership | membership_id | none                                               |
| Trainer    | trainer_id    | none                                               |
| Member     | member_id     | membership_id → Membership, trainer_id → Trainer   |
| Payment    | payment_id    | member_id → Member                                 |

Relationships: Membership → Member (1:N), Trainer → Member (1:N), Member → Payment (1:N).

Deletes use `PROTECT`. A membership or trainer that still has members, or a member that still has payments, cannot be deleted. The app shows an error message instead, so no data is lost or left orphaned.

## Setup (Windows)

1. **Prerequisites:** Python 3.12+, SQL Server (Express or Developer), SSMS, and ODBC Driver 18 for SQL Server.
2. **Create the database:** run [sql/00_create_database.sql](sql/00_create_database.sql) in SSMS.
3. **Install the packages** (includes the SQL Server driver):
   ```powershell
   pip install -r requirements-local.txt
   ```
4. **Connection settings.** The defaults are `localhost\SQLEXPRESS`, database `GymDB`, and Windows authentication. If your instance is different, set the host:
   ```powershell
   $env:GYM_DB_HOST = "localhost"
   ```
   Other settings: `GYM_DB_NAME` and `GYM_DB_DRIVER` (see [gym_project/settings.py](gym_project/settings.py)).
5. **Create the tables:**
   ```powershell
   python manage.py migrate
   ```
6. **(Optional) Load sample data:** run [sql/01_sample_data.sql](sql/01_sample_data.sql) in SSMS on an empty database.
7. **Start the server:**
   ```powershell
   python manage.py runserver 8001
   ```
   Open `http://127.0.0.1:8001/` in your browser.
   Port 8000 may already be in use (for example by MySQL), so 8001 is used here.

## Deployment (Render, PostgreSQL)

The hosted version uses PostgreSQL instead of SQL Server, because a hosted app cannot reach a SQL Server instance on your PC. The settings choose the database from the `DATABASE_URL` variable.

1. Push the repo to GitHub.
2. In the Render dashboard, choose **New → Blueprint** and select this repo. [render.yaml](render.yaml) creates the web service and a free PostgreSQL database.
3. Render sets `DJANGO_SECRET_KEY`, `DATABASE_URL` and the HTTPS settings. The build runs `collectstatic`, and the start command runs `migrate` before starting gunicorn.
4. Open the URL Render gives you (`https://<service-name>.onrender.com`).

Notes:
- The app has no login yet, so anyone with the link can add, edit or delete records.
- Render's free PostgreSQL database expires after about 30 days unless upgraded.
- The free web service sleeps when idle, so the first request after a pause can take up to a minute.

## Tests

The tests can run on SQLite, so they do not need SQL Server:

```powershell
$env:GYM_DB = "sqlite"
python manage.py test gym
```

To run them against SQL Server instead, unset `GYM_DB` and run the same `test` command.

## SSMS practice scripts

| File | Contents |
|------|----------|
| [sql/00_create_database.sql](sql/00_create_database.sql) | Creates the GymDB database |
| [sql/01_sample_data.sql](sql/01_sample_data.sql) | Sample rows. Some members have no payments and one trainer has no members, so the OUTER and ANTI JOIN examples show results |
| [sql/02_join_practice.sql](sql/02_join_practice.sql) | 19 JOIN concepts: INNER, LEFT, RIGHT, FULL, CROSS, SELF, NON-EQUI SELF, multiple JOINs, SEMI, ANTI, THETA, and the NATURAL JOIN concept |
| [sql/03_aggregates_and_clauses.sql](sql/03_aggregates_and_clauses.sql) | SUM, AVG, MIN, MAX, COUNT, COUNT DISTINCT, WHERE, GROUP BY, HAVING, ORDER BY, and the order of actions |

Note: SQL Server does not support NATURAL JOIN directly. SEMI and ANTI JOINs are written with `EXISTS` and `NOT EXISTS`.

## Project structure

```
Gym/
├── manage.py
├── requirements.txt
├── gym_project/          # settings, root URLs, WSGI/ASGI
├── gym/                  # main app
│   ├── models.py         # 4 tables, validators and CHECK constraints
│   ├── forms.py          # CRUD forms and the main registration form
│   ├── views.py          # home (atomic save), CRUD, join report, normalization
│   ├── urls.py
│   ├── tests.py
│   ├── migrations/
│   ├── templates/gym/    # HTML templates
│   └── static/gym/       # CSS and JavaScript
└── sql/                  # SSMS practice scripts
```

## Viva notes

- **Database / DBMS / RDBMS:** a database is an organized collection of data. A DBMS is the software that manages it. An RDBMS stores data as tables (rows and columns) linked by relationships. SQL Server is an RDBMS.
- **Primary Key:** uniquely identifies each row (for example, `member_id`).
- **Foreign Key:** references the Primary Key of another table (for example, `Member.membership_id`).
- **One-to-Many:** one parent row relates to many child rows (one Membership, many Members).
- **Constraints:** rules the database enforces, such as PK, FK, NOT NULL and CHECK.
- **Data validation:** checks applied before data is saved (Django forms and validators, plus JavaScript in the browser).
- **Transaction:** several steps treated as one unit. All succeed and are committed, or all fail and are rolled back. The registration form uses `transaction.atomic()` for this.
- **Normalization:** 1NF (atomic values), 2NF (no partial dependency), 3NF (no transitive dependency). See the Normalization page in the app for details.
