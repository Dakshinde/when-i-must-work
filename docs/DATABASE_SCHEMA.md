# Logical Database Schema
## When I Must Work

**Status:** Proposed logical model; final SQLAlchemy columns and constraints follow after business-rule decisions.

## 1. Design principles

- Use relational tables and foreign keys for core workforce entities.
- Keep brand/process demand separate from employee assignments and availability.
- Store roster output separately from the rules used to generate it.
- Use date-based records for leave, comp-off and roster entries.
- Prefer explicit status fields over deleting records that may be referenced historically.

## 2. Proposed entities

### Pod
Represents an internal operational team.
- `id` (PK)
- `name` (unique)
- `lead_employee_id` (nullable FK to Employee; resolve circular relationship carefully)
- `is_active`
- timestamps

### Employee
Represents a workforce member.
- `id` (PK)
- `employee_code` (unique)
- `full_name`
- `email` (optional; unique if supplied)
- `pod_id` (FK to Pod, nullable if not assigned)
- `is_active`
- timestamps

### Brand
Represents a D2C client brand.
- `id` (PK)
- `name` (unique)
- `is_active`
- timestamps

### Process
Represents an operational work category, e.g. Customer Support, Retention or NDR.
- `id` (PK)
- `name` (unique)
- `description` (optional)
- `is_active`

### BrandProcess
Represents one process operated for one brand; this is the coverage-demand unit.
- `id` (PK)
- `brand_id` (FK to Brand)
- `process_id` (FK to Process)
- `minimum_staff` (positive integer)
- `calendar_type` (e.g. `ALL_DAYS`, `EXCEPT_HOLIDAYS`, `SELECTED_WEEKDAYS`)
- `operating_weekdays` (representation to be chosen: child table or validated array)
- `is_active`
- unique constraint on `(brand_id, process_id)` unless multiple service configurations are required

### Assignment
Maps an employee to a BrandProcess.
- `id` (PK)
- `employee_id` (FK to Employee)
- `brand_process_id` (FK to BrandProcess)
- `start_date`, `end_date` (nullable end date)
- `is_active`
- unique/overlap rule to prevent duplicate active assignments for the same employee and pair

### EmployeeWeeklyOff
Represents an employee's recurring weekly-off pattern.
- `id` (PK)
- `employee_id` (FK to Employee)
- `weekday` (standardised integer/enum)
- `effective_from`, `effective_to`
- optional `pattern_group` if rotating patterns are approved

### AvailabilityException
Represents date-specific employee unavailability.
- `id` (PK)
- `employee_id` (FK to Employee)
- `date`
- `type` (`LEAVE`, `COMP_OFF`, or other approved employee-specific unavailability)
- `reason` (optional)
- `status` if requests/approval are later required; MVP may store confirmed exceptions only

### Holiday / CalendarException
Represents a holiday or closure with explicit scope.
- `id` (PK)
- `date`
- `name`
- `scope_type` (e.g. `GLOBAL`, `BRAND`, `BRAND_PROCESS`)
- `brand_id` (nullable FK)
- `brand_process_id` (nullable FK)

This entity models operating closures. It must not automatically imply an employee weekly off.

### Roster
Represents one generated roster version for a month.
- `id` (PK)
- `year`, `month`
- `status` (e.g. `DRAFT`, `GENERATED`, `REVIEWED`, `PUBLISHED` if publishing is implemented)
- `generated_at`
- `validation_status` (`NOT_RUN`, `VALID`, `HAS_ISSUES`, `STALE`)
- optional `created_by` when user identity exists

### RosterEntry
Represents an employee scheduled for a BrandProcess on a date.
- `id` (PK)
- `roster_id` (FK to Roster)
- `employee_id` (FK to Employee)
- `brand_process_id` (FK to BrandProcess)
- `work_date`
- `source` (`GENERATED`, `MANUAL`)
- timestamps

### ValidationIssue (optional persisted snapshot)
Stores validation output for a roster version/run if historical review is needed.
- `id` (PK)
- `roster_id` (FK to Roster)
- `issue_code`
- `severity`
- `work_date`
- `brand_process_id` (nullable FK)
- `employee_id` (nullable FK)
- `required_count`, `scheduled_count`, `shortage` (nullable as applicable)
- `message`

For a very small MVP, validation issues may initially be computed and returned without a separate table. Persist them only if the UI needs history/audit.

## 3. Relationship summary

- Pod 1—many Employees.
- Brand 1—many BrandProcesses.
- Process 1—many BrandProcesses.
- Employee many—many BrandProcesses through Assignment.
- Employee 1—many EmployeeWeeklyOff records.
- Employee 1—many AvailabilityExceptions.
- Roster 1—many RosterEntries.
- Employee 1—many RosterEntries.
- BrandProcess 1—many RosterEntries.

## 4. Important constraints and indexes

- `minimum_staff > 0`.
- Foreign keys must reference existing records.
- A roster entry must not duplicate the same `(roster_id, employee_id, brand_process_id, work_date)` tuple.
- Index roster entries by `(roster_id, work_date)`, `(employee_id, work_date)` and `(brand_process_id, work_date)`.
- Index availability exceptions by `(employee_id, date)`.
- Ensure assignment effective dates are valid (`end_date` is null or not before `start_date`).
- Enforce employee same-day capacity in service logic unless a stronger database design is adopted.

## 5. Deliberately not modelled in MVP

Customer tickets, customers, orders, channel-specific skills, payroll, shift start/end times, notifications and complex approval workflows.

## 6. Open schema decisions

Before implementing migrations, resolve the same-day employee capacity rule, holiday scope, weekday-pattern representation, minimum-staff date overrides and roster regeneration/edit behaviour. Avoid adding optional tables until a requirement needs them.
