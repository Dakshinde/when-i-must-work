# When I Must Work
### Smart Workforce Roster Management System

A web-based workforce planning and roster management application designed to help operations managers organise employees, manage availability, generate monthly work schedules, and identify staffing conflicts across multiple brands and business processes.

---

## 1. Project Overview

Operations teams working across multiple brands and processes need to coordinate employee assignments, weekly offs, planned leaves, operating calendars, and minimum staffing requirements.

Managing these activities manually can lead to scheduling conflicts, understaffing, uneven resource allocation, and limited visibility into daily operations.

**When I Must Work** provides a centralised platform for managing workforce operations and generating monthly employee rosters.

The system is designed around one central operational question:

> Who is working today, and what are they working on?

### Primary User
Operations Manager

### Core Business Structure

- Multiple brands
- Multiple processes within each brand
- Employees organised into pods
- Employees eligible to work across multiple brand-process combinations
- Configurable operating calendars
- Minimum staffing requirements per brand-process combination

### Supported Processes

- CS — Customer Support
- ACC — Abandoned Cart Conversions
- RET — Retention
- NDR — Non-Delivery Report Management

---

## 2. Features

### Dashboard
- Daily workforce overview.
- Employee working, weekly-off and leave status.
- Published roster information.
- Staffing coverage visibility.
- Operational issue summaries.

### Employee Management
- Create and manage employee records.
- Organise employees into pods.
- Associate employees with pod leads.
- Manage employee eligibility across brands and processes.
- Configure weekly offs.

### Brand & Process Management
- Manage multiple brands.
- Configure processes under each brand.
- Configure operating weekdays.
- Configure Sunday and public holiday operations.
- Set minimum daily staffing requirements.

### Availability Management
- Configure employee weekly offs.
- Record planned leaves.
- Manage leave approval status.
- Manage public holidays.
- Apply availability rules during roster generation and validation.

### Monthly Roster Management
- Generate monthly employee rosters.
- Allocate employees according to eligibility and availability.
- View assignments by employee and date.
- Filter roster information by pod.
- Edit individual roster assignments.
- Validate roster changes.
- Publish validated rosters.

### Conflict Detection and Validation
The system checks for:

- Inactive employees.
- Invalid or inactive brand-process combinations.
- Missing or inactive employee assignments.
- Weekly-off conflicts.
- Approved leave conflicts.
- Non-operating days.
- Minimum staffing and coverage gaps.

The system identifies unresolved issues rather than silently treating an incomplete roster as valid.

---

## 3. Technology Stack

| Layer | Technology |
|---|---|
| Frontend | React 19 |
| Build Tool | Vite |
| Styling | Tailwind CSS 4 and custom CSS |
| Backend | Python, FastAPI |
| ORM | SQLAlchemy |
| Database | PostgreSQL |
| Database Migrations | Alembic |
| Database Driver | Psycopg 3 |
| Validation & Testing | Pytest |
| API Documentation | FastAPI Swagger UI |
| Version Control | Git and GitHub |

---

## 4. System Architecture

The application follows a frontend-backend architecture.

```text
             Operations Manager
                     |
                     v
           React Frontend (Vite)
                     |
                REST API
                     |
                     v
             FastAPI Backend
                     |
          +----------+----------+
          |          |          |
          v          v          v
       API Routes  Services  Validation
          |          |          |
          +----------+----------+
                     |
                     v
               SQLAlchemy ORM
                     |
                     v
                 PostgreSQL
```

### Frontend

The React frontend provides the operational interface for managing employees, brands, processes, availability, rosters and conflicts.

It communicates with the backend through REST API requests.

### Backend

FastAPI handles:

- HTTP requests and responses.
- Request validation.
- Business logic.
- Workforce management.
- Scheduling and roster generation.
- Roster validation.
- Publishing rules.

### Database

PostgreSQL stores the application's persistent workforce and scheduling data.

SQLAlchemy manages database interactions, while Alembic maintains schema migrations.

---

## 5. Database Design

The database is organised around workforce management and roster operations.

| Entity | Responsibility |
|---|---|
| Employee | Employee information and status |
| Pod | Workforce grouping |
| Brand | Business brand information |
| Process | Business process information |
| BrandProcess | Process configuration under a brand |
| Assignment | Employee eligibility for a brand-process combination |
| WeeklyOff | Employee weekly-off configuration |
| Leave | Employee planned leave records |
| PublicHoliday | Public holiday calendar |
| Roster | Monthly roster and version information |
| RosterEntry | Individual employee daily assignments |
| ValidationIssue | Scheduling and validation issues |

### Important Relationships

- Employees belong to pods.
- Pods can have designated employee leads.
- Brands can contain multiple processes.
- BrandProcess records define the operational requirements for each combination.
- Employees can have multiple resource assignments.
- Rosters contain individual daily roster entries.
- Validation issues are associated with roster validation.

Database schema changes are managed through Alembic migrations.

---

## 6. Scheduling Engine

The scheduling engine is implemented using deterministic Python business rules.

It does not depend on an external AI model to make scheduling decisions.

### Scheduling Workflow

```text
        Select Month
             |
             v
     Load Active Employees
             |
             v
     Evaluate Operating Days
             |
             v
     Check Employee Availability
             |
             v
     Check Resource Eligibility
             |
             v
     Allocate Employees
             |
             v
     Calculate Staffing Coverage
             |
             v
      Generate Monthly Roster
             |
             v
       Validate Roster
             |
        +----+----+
        |         |
        v         v
     Issues    Validated
        |         |
        v         v
     Draft     Publish
```

### Key Scheduling Rules

**1. Resource Eligibility**

An employee can only be allocated to a brand-process combination for which they have an active assignment.

**2. Employee Availability**

Employees cannot be assigned on their configured weekly-off days or during approved leave periods.

**3. Operating Calendars**

Each brand-process combination can have its own operating calendar.

**4. Minimum Staffing**

The scheduler evaluates whether the required number of eligible employees is available for each operating day.

**5. Coverage Gaps**

If minimum staffing cannot be achieved, the roster records the coverage gap with relevant information.

**6. Deterministic Allocation**

Scheduling decisions follow defined Python business rules, making the allocation process predictable and testable.

### Roster Lifecycle

The application supports the following roster statuses:

- Draft
- Validated
- Published
- Superseded

A roster must pass validation before publication.

Published rosters cannot be silently overwritten by regeneration.

Editing a validated roster returns it to Draft status and requires validation again.

---

## 7. API Documentation

The backend exposes REST API endpoints grouped by functionality.

| API Group | Responsibility |
|---|---|
| Dashboard | Daily workforce overview |
| Workforce | Employee and pod management |
| Catalog | Brand and process management |
| Scheduling Setup | Assignments, weekly offs and availability |
| Rosters | Generation, retrieval, editing, validation and publishing |

### Important Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/` | API availability |
| GET | `/health` | Backend and database health |
| GET | `/api/v1/dashboard/today` | Daily dashboard data |
| POST | `/api/v1/rosters/generate` | Generate a monthly roster |
| GET | `/api/v1/rosters` | Retrieve monthly roster information |

Additional endpoint details are available through Swagger.

**Swagger UI:**

`http://127.0.0.1:8000/docs`

---

## 8. Local Development Setup

### Prerequisites

Install the following:

- Python 3.11 or compatible supported version.
- Node.js and npm.
- PostgreSQL.
- Git.

### Clone the Repository

```bash
git clone https://github.com/Dakshinde/when-i-must-work.git

cd when-i-must-work
```

### Backend Setup

Navigate to the backend:

```bash
cd backend
```

Create a virtual environment:

```bash
python3 -m venv .venv
```

Activate it:

```bash
source .venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

### Configure Environment Variables

Create a `.env` file inside the `backend` directory.

```env
DB_USER=your_postgres_username
DB_PASSWORD=your_postgres_password
DB_HOST=localhost
DB_PORT=5432
DB_NAME=when_i_must_work
```

Create the PostgreSQL database before starting the application.

### Apply Database Migrations

From the backend directory:

```bash
alembic upgrade head
```

### Start the Backend

```bash
PYTHONPATH=. uvicorn app.main:app --reload
```

Backend:

`http://127.0.0.1:8000`

API documentation:

`http://127.0.0.1:8000/docs`

Health check:

`http://127.0.0.1:8000/health`

---

## 9. Frontend Setup

Open another terminal and navigate to the frontend:

```bash
cd frontend
```

Install dependencies:

```bash
npm install
```

Start the development server:

```bash
npm run dev
```

The frontend will be available at the local Vite development URL, normally:

`http://localhost:5173`

The backend must be running for API-dependent functionality.

---

## 10. Testing

### Backend Tests

Run from the backend directory with the virtual environment activated:

```bash
PYTHONPATH=. python -m pytest -q
```

The automated backend tests cover workforce management, scheduling, roster generation, validation and publishing behaviour.

The test configuration uses a separate PostgreSQL test database to avoid modifying application data.

### Frontend Production Build

Run from the frontend directory:

```bash
npm run build
```

This verifies that the frontend can be compiled into production assets.

---

## 11. Deployment

The application is designed to be deployed as separate frontend, backend and database services.

| Component | Deployment Requirement |
|---|---|
| Frontend | Static web hosting |
| Backend | Python-compatible web service |
| Database | Managed PostgreSQL |

### Production Configuration

The backend requires the following environment variables:

```env
DB_USER=
DB_PASSWORD=
DB_HOST=
DB_PORT=
DB_NAME=
```

These values must be configured in the backend hosting provider's environment settings.

Do not commit `.env` files, database passwords or other credentials to GitHub.

Before deployment:

1. Provision a production PostgreSQL database.
2. Configure backend environment variables.
3. Apply Alembic migrations.
4. Deploy the FastAPI application.
5. Configure the frontend API base URL.
6. Configure backend CORS for the deployed frontend origin.
7. Deploy the frontend.
8. Verify the `/health` endpoint and test the main application workflows.

### Live Application

- Frontend: To be added after deployment.
- Backend API: To be added after deployment.
- Swagger Documentation: To be added after deployment.

---

## 12. Engineering Decisions

Important architectural and business decisions are documented in:

- `docs/DECISIONS.md`
- `docs/TECHNICAL_DESIGN.md`
- `docs/DATABASE_SCHEMA.md`
- `docs/API_SPEC.md`
- `docs/TEST_PLAN.md`

Some important implementation decisions include:

- Employees can have multiple active resource assignments.
- An employee can only be assigned to one resource per day.
- Approved leaves block employee availability.
- Brand-process combinations maintain their own operating calendars.
- Roster generation can complete while recording staffing gaps.
- Published rosters are protected against silent replacement.
- Manual edits require revalidation before publication.
- Scheduling uses deterministic business rules.

---

## 13. Project Structure

```text
when-i-must-work/
│
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   └── routes/
│   │   ├── core/
│   │   ├── db/
│   │   ├── models/
│   │   ├── repositories/
│   │   ├── schemas/
│   │   └── services/
│   │       └── scheduling/
│   │
│   ├── migrations/
│   │   └── versions/
│   │
│   ├── tests/
│   ├── requirements.txt
│   └── alembic.ini
│
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── pages/
│   │   ├── services/
│   │   ├── data/
│   │   ├── App.jsx
│   │   └── main.jsx
│   │
│   ├── package.json
│   └── vite.config.js
│
├── docs/
│   ├── DECISIONS.md
│   ├── PRD.md
│   ├── TECHNICAL_DESIGN.md
│   ├── DATABASE_SCHEMA.md
│   ├── API_SPEC.md
│   └── TEST_PLAN.md
│
└── README.md
```

---

## 14. Project Status

The core application implementation includes:

- Workforce and pod management.
- Brand and process configuration.
- Employee assignments and availability.
- Monthly roster generation.
- Roster validation and conflict detection.
- Manual roster editing.
- Roster publishing.
- Dashboard and frontend API integration.

Production deployment and live environment verification are the remaining delivery steps.

---

## Repository

GitHub: https://github.com/Dakshinde/when-i-must-work

**When I Must Work — Smart Workforce Roster Management System**