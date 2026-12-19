# API Specification
## When I Must Work

**Status:** Initial REST contract proposal; endpoint payloads should be refined alongside Pydantic schemas.

## 1. Conventions

- Base path: `/api/v1` for product endpoints.
- Format: JSON over HTTP.
- Dates: ISO 8601 calendar date, `YYYY-MM-DD`.
- IDs: opaque integer or UUID identifiers; choose one consistently before migrations (UUID is preferable for externally exposed IDs, integer is simpler for a time-boxed MVP).
- List endpoints should support pagination if dataset size requires it; initial sample dataset is small.
- Validation failures use `422`; missing resources use `404`; unexpected failures use `500` without leaking secrets.

## 2. Health

- `GET /health` — returns application status and database connectivity. Existing development health route may remain at `/health` during setup.

## 3. Workforce configuration

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/v1/employees` | List employees; filters: `pod_id`, `is_active` |
| POST | `/api/v1/employees` | Create employee |
| GET | `/api/v1/employees/{employee_id}` | Get employee |
| PATCH | `/api/v1/employees/{employee_id}` | Update/deactivate employee |
| GET/POST | `/api/v1/pods` | List/create pods |
| GET/PATCH | `/api/v1/pods/{pod_id}` | Get/update pod |

### Implemented catalog API behavior

- Brands support list/create/get/update. Brand names are unique; optional colors must be six-digit hexadecimal values (for example `#336699`).
- Processes support list/create/get/update. Process codes and names are independently unique.
- Brand-process configurations connect an existing brand and process, require positive `min_staff`, and prevent duplicate pairs.
- `operating_weekdays` uses Python weekday numbering: Monday `0` through Sunday `6`. Create defaults to all seven days; update replaces the weekday set when the field is supplied. An empty list means the process has no regular operating weekdays.
- Deactivation is represented by `is_active=false`; records are not hard-deleted, preserving historical roster and assignment references.

### Implemented workforce API behavior

- Employee creation requires `employee_code` and `name`. `pod_id` is optional only when `is_active` is `false`; active employees must belong to a pod.
- Employee codes and pod names are unique. Duplicate values return `409`.
- Pod creation requires an existing employee who is not yet assigned to a pod. The service creates the pod, assigns the employee to it, and activates that employee as the initial pod lead in one transaction. This supports the database's circular lead/member relationship without weakening its constraints.
- To bootstrap the first pod: create an inactive employee, create a pod using that employee's ID as `lead_employee_id`, then create other active employees with that pod's ID.
- Employee list filters: `pod_id` and `is_active`. Pod and employee endpoints return response schemas rather than raw ORM objects.
- A current pod lead cannot be moved to another pod until pod leadership is reassigned.
| GET/POST | `/api/v1/brands` | List/create brands |
| GET/PATCH | `/api/v1/brands/{brand_id}` | Get/update brand |
| GET/POST | `/api/v1/processes` | List/create processes |
| GET/PATCH | `/api/v1/processes/{process_id}` | Get/update process |
| GET/POST | `/api/v1/brand-processes` | List/create brand-process requirements |
| PATCH | `/api/v1/brand-processes/{id}` | Update calendar/minimum staffing |
| GET/POST | `/api/v1/assignments` | List/create employee assignments |
| PATCH | `/api/v1/assignments/{id}` | Update/end an assignment |

## 4. Availability

| Method | Endpoint | Purpose |
|---|---|---|
| GET/POST | `/api/v1/employees/{id}/weekly-offs` | Read/create recurring weekly-off patterns |
| GET/POST | `/api/v1/availability-exceptions` | List/create leave or comp-off dates |
| PATCH/DELETE | `/api/v1/availability-exceptions/{id}` | Update/cancel an exception |
| GET/POST | `/api/v1/calendar-exceptions` | List/create holidays/closures |

## 5. Roster

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/api/v1/rosters/generate` | Generate a roster for a year/month |
| GET | `/api/v1/rosters` | List roster periods/versions |
| GET | `/api/v1/rosters/{roster_id}` | Get roster metadata and summary |
| GET | `/api/v1/rosters/{roster_id}/entries` | List entries; filters: date, employee, pod, brand, process |
| PATCH | `/api/v1/rosters/{roster_id}/entries/{entry_id}` | Manually edit an entry, subject to validation |
| POST | `/api/v1/rosters/{roster_id}/validate` | Re-run validation and return issues |
| GET | `/api/v1/rosters/{roster_id}/issues` | Get latest validation issues |

Generation request proposal:

```json
{
  "year": 2027,
  "month": 1
}
```

Generation response proposal:

```json
{
  "roster_id": 1,
  "year": 2027,
  "month": 1,
  "version": 1,
  "status": "Draft",
  "validation_status": "NO_ISSUES",
  "summary": {
    "entries_created": 120,
    "coverage_gaps": 0,
    "hard_conflicts": 0
  }
}
```

The response includes the generated draft version and reports unresolved coverage gaps.
IDs and counts above are illustrative, not fixed requirements.

## 6. Dashboard / schedule queries

- `GET /api/v1/dashboard/today` — employee-wise schedule for today's date, unavailable employees/statuses as appropriate, and coverage-gap summary.
- `GET /api/v1/schedule` — date-range schedule with optional filters `employee_id`, `pod_id`, `brand_id`, `process_id`.

## 7. Validation issue shape

```json
{
  "code": "COVERAGE_GAP",
  "severity": "ERROR",
  "date": "2027-01-12",
  "brand_id": 4,
  "process_id": 2,
  "required_count": 2,
  "scheduled_count": 1,
  "shortage": 1,
  "message": "One additional eligible employee is required."
}
```

Other initial hard-conflict codes may include `EMPLOYEE_UNAVAILABLE`, `EMPLOYEE_NOT_ASSIGNED`, `DUPLICATE_ROSTER_ENTRY` and `EMPLOYEE_DOUBLE_BOOKED` (only if same-day double-booking is disallowed).

## 8. API design rules

- Use Pydantic request and response schemas; do not return raw ORM objects.
- Keep business logic in services, not route handlers.
- Return validation issues as structured domain output, not HTTP 500 errors.
- Any edit to roster entries or relevant source data must mark the roster validation as stale until revalidated.
- Authentication/authorisation is deferred until product requirements establish roles and access needs; do not expose a public production deployment without appropriate protection.

## 4.1 Assignments and availability implementation

- `GET/POST /api/v1/assignments`; `PATCH /api/v1/assignments/{id}`
- `GET/POST /api/v1/employees/{id}/weekly-offs`; `DELETE /api/v1/employees/{id}/weekly-offs/{weekly_off_id}`
- `GET/POST /api/v1/availability-exceptions`; `PATCH /api/v1/availability-exceptions/{id}`
- `GET/POST /api/v1/calendar-exceptions`

Assignment and leave date ranges are inclusive. Only active assignments are eligible; only Approved leave blocks availability. Weekday numbering is Monday=0 through Sunday=6. Comp-off is outside the MVP.
