# Technical Design
## When I Must Work

**Status:** Initial design baseline; refine before implementation of domain modules.

## 1. Architecture overview

A single repository contains two independently run applications:

```text
Browser
  React + Vite + Tailwind
          | HTTP/JSON
          v
      FastAPI application
          |
          +-- API routers (request/response handling)
          +-- Domain services (business rules)
          |      +-- roster generation
          |      +-- roster validation
          +-- Repositories / SQLAlchemy queries
          |
          v
      PostgreSQL
```

The frontend must not implement authoritative scheduling or coverage rules. FastAPI services are the source of truth.

## 2. Technology choices

- React + Vite + Tailwind CSS for the user interface.
- FastAPI for HTTP APIs and request validation.
- PostgreSQL for persistent relational data.
- SQLAlchemy 2.x for ORM and database sessions.
- Pydantic for API schemas/settings.
- Pytest and HTTPX for automated tests.

## 3. Backend module responsibilities

| Module | Responsibility |
|---|---|
| `app/api/routes/` | HTTP endpoints, dependency injection, status codes |
| `app/core/` | Configuration and shared application concerns |
| `app/db/` | Engine, session factory and declarative Base |
| `app/models/` | SQLAlchemy persistence models |
| `app/schemas/` | Pydantic request/response schemas |
| `app/repositories/` | Focused database access functions (introduce where useful) |
| `app/services/` | Use cases and domain logic |
| `app/services/scheduling/` | Roster generation, coverage validation and conflict types |
| `tests/` | Unit and API integration tests |

Keep route handlers thin. Do not put scheduling algorithms inside route functions or SQLAlchemy models.

## 4. Scheduling design

### 4.1 Demand construction

For each date in the selected month and each configured brand/process pair:
1. Determine whether that pair operates on the date using its calendar and holiday rules.
2. If closed, it has no staffing demand for that date.
3. If open, create a demand requirement equal to its configured minimum headcount.

### 4.2 Eligible supply

For each demand requirement, eligible employees are those who:

- have an active assignment to that exact brand-process pair on the target date;
- are active employees;
- are available on the date (not on a configured weekly off or approved leave);
- have not already been allocated to another brand-process on the same date.

An employee may have multiple active assignments but can be allocated to no more than one brand-process per day.

Pending leave does not block availability. Comp-offs are excluded from the MVP.

### 4.3 Generation

Use deterministic rule-based scheduling, not an LLM. The generator should:
- work from stable, sorted inputs so identical data produces identical results;
- allocate eligible employees to open requirements;
- respect employee availability and the same-day capacity rule;
- retain a record of the generated roster and its period;
- leave unmet demand visible rather than inventing coverage.

The first version should favour explainability and predictable behaviour over advanced optimisation. Any tie-breaking rule (e.g. least-loaded eligible employee, then stable employee ID) must be documented and tested before implementation.

The monthly generator processes dates in calendar order and active brand-process
configurations in stable ID order. For each date it uses deterministic
maximum-cardinality matching against the required staffing slots, with eligible
employees ordered by their monthly assignment count and then employee ID. This
fills as much demand as possible without double-booking an employee; any
remaining shortage is recorded as a coverage-gap issue.

### 4.4 Validation

Implement validation independently from generation. For every open brand/process/date:
- calculate required headcount;
- count distinct eligible scheduled employees;
- calculate shortage = max(required - scheduled, 0);
- emit a structured coverage-gap issue when shortage > 0.

Also detect hard conflicts such as scheduling an unavailable employee, scheduling an employee without the required assignment, duplicate entries, or same-day double-booking if the capacity rule prohibits it.

A roster's validation state must become stale after relevant roster, assignment, calendar or availability changes. Do not display an old successful validation as current.

## 5. Frontend design direction

- `pages/` contains route-level screens.
- `components/layout/` contains app shell/navigation.
- `components/common/` contains reusable controls, badges, tables and empty states.
- `components/dashboard/` contains dashboard-specific widgets.
- `services/` contains API client functions; components should not construct raw fetch calls everywhere.
- `hooks/` contains reusable client-side state/behaviour.
- `utils/` contains formatting and presentation helpers, not business-rule authority.

Initial screen direction: manager dashboard with employee-wise today's schedule, status, brand/process assignment, filters and a visible coverage-gap summary.

## 6. Error handling and observability

- Use consistent API error responses and meaningful HTTP status codes.
- Validate request payloads with Pydantic.
- Log unexpected backend errors without exposing secrets or database credentials.
- Return structured validation issues as normal domain results, not generic server errors.

## 7. Security and configuration

- Store secrets in `backend/.env`; commit only `.env.example` with placeholders.
- Ensure `.env`, `.venv`, `node_modules`, caches and build outputs are ignored by Git.
- Use a dedicated database role, not the PostgreSQL superuser, from the application.
- Use SQLAlchemy bound parameters/ORM operations; never build SQL by concatenating untrusted input.

## 8. Migrations and sample data

Use Alembic for schema migrations before the schema begins changing frequently. Keep fictional sample-data creation in a repeatable seed script. Seed data should cover single-employee and multi-employee brand/process combinations, multiple operating patterns, cross-brand assignments and availability conflicts.

## 9. Deployment direction

Deploy frontend and backend as separate services and use a managed PostgreSQL instance or an appropriately hosted PostgreSQL service. Configure environment variables in the hosting provider. Exact provider choice is deferred until the MVP works locally.

## 10. Confirmed scheduling decisions

The scheduling implementation must follow the confirmed business rules in `docs/DECISIONS.md`. This section summarises their technical implications.

### 10.1 Employee capacity

- An employee can have multiple active brand-process assignments.
- An employee can be allocated to no more than one brand-process per day.
- Same-day double-booking is a validation conflict.

### 10.2 Operating calendar

- Use the central Indian public holiday calendar.
- Each brand-process independently determines whether it operates on public holidays.
- Normal operating weekdays are configured per brand-process.
- Inactive brand-process combinations do not create staffing demand.

### 10.3 Minimum staffing

- Each active brand-process has one fixed minimum staffing requirement.
- The requirement applies to every day the brand-process operates.
- Date-specific and weekday-specific staffing overrides are excluded from the MVP.

### 10.4 Weekly offs and availability

- Weekly offs are configured per employee.
- Sunday is the common/default weekly off, not a universal rule.
- Approved leave blocks availability; pending leave does not.
- The scheduler must not silently override weekly offs or approved leave.

### 10.5 Roster lifecycle and versioning

- The first monthly generation creates Version 1 in Draft status.
- Regeneration creates a new version with an incremented version number.
- A previous draft is retained and marked Superseded.
- Manual edits from an earlier version are not automatically carried into a regenerated version.
- Published rosters must never be silently overwritten.
- Generating a replacement after publication requires explicit manager action.
- Previous versions and their roster entries must remain available for historical reference.

### 10.6 Coverage gaps

- The generator must retain unmet staffing demand as visible coverage gaps.
- Coverage gaps must identify the affected brand, process, date, required staffing, assigned staffing and a reason where determinable.
- The system must not invent coverage to satisfy minimum staffing.

### 10.7 Source of truth

`docs/DECISIONS.md` is the authoritative record of confirmed product and scheduling decisions. If this technical summary and the decisions document ever differ, update the technical design to match the confirmed decision.
