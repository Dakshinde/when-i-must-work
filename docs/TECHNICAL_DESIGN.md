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
- have an active assignment to that exact brand/process pair;
- are active employees;
- are available on the date (not on weekly off, leave, comp-off or applicable holiday/unavailability);
- have not already been allocated in a way that violates the agreed MVP capacity rule.

**Important unresolved rule:** Whether an employee may cover multiple brand/process requirements on the same date is a capacity/business rule that must be clarified before finalising the generator. Safe MVP default: do not double-book an employee on the same date unless the product owner explicitly approves multi-assignment on the same day.

### 4.3 Generation

Use deterministic rule-based scheduling, not an LLM. The generator should:
- work from stable, sorted inputs so identical data produces identical results;
- allocate eligible employees to open requirements;
- respect employee availability and the same-day capacity rule;
- retain a record of the generated roster and its period;
- leave unmet demand visible rather than inventing coverage.

The first version should favour explainability and predictable behaviour over advanced optimisation. Any tie-breaking rule (e.g. least-loaded eligible employee, then stable employee ID) must be documented and tested before implementation.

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

## 10. Decisions still required before scheduling implementation

1. Same-day employee capacity: can one employee cover more than one brand/process on a date?
2. Holiday scope: global company holiday, brand-specific closure, employee-specific holiday, or a combination?
3. Minimum staffing: constant per brand/process or date-specific overrides?
4. Weekly-off representation: fixed weekday pattern, rotating pattern, or both?
5. Roster edit semantics: manual edits override generated assignments until regeneration, or does regeneration replace the full month?

Do not hide these decisions inside code defaults. Resolve and document them before implementing the scheduling engine.
