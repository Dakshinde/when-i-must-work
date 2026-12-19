# Database Schema
## When I Must Work

**Status:** Implemented database foundation; scheduling services remain future work.

All primary keys use PostgreSQL integers. Mutable records use timezone-aware
`created_at` and `updated_at` timestamps. Foreign keys use `ON DELETE RESTRICT`
and ORM relationships do not cascade deletes, preserving records referenced by
rosters and validation history.

## Workforce and demand

- **Pod** has a unique name and a required lead Employee. The lead must belong
  to that Pod; the database uses a deferred composite foreign key for this
  circular relationship.
- **Employee** has a unique employee code, a name, optional email, active state
  and Pod membership. Active employees must have a Pod.
- **Brand** has a unique name, optional six-digit hex colour and active state.
- **Process** has a unique code and name, optional description and active
  state. Process codes are not limited to the initial catalogue.
- **BrandProcess** uniquely joins a Brand and Process, stores positive
  `min_staff`, active state, and `holiday_operating`. Holiday operation is
  configured per BrandProcess, not per PublicHoliday.
- **BrandProcessOperatingWeekday** stores each BrandProcess operating weekday
  as a separate row (`0` Monday through `6` Sunday). An empty set means no
  weekly operating days have been configured; it does not imply all days.
- **Assignment** joins one Employee and one BrandProcess over inclusive
  `start_date` and optional inclusive `end_date` bounds. Identical
  `(employee_id, brand_process_id, start_date)` records are prohibited, while
  overlapping assignment periods are allowed.

## Availability

- **WeeklyOff** stores one row per employee and weekday. Duplicate weekdays for
  an employee are prohibited. Roster generation must treat these as hard
  availability constraints and must not override them silently.
- **Leave** stores an employee, inclusive date range, status and optional
  reason. Valid statuses are `Pending`, `Approved`, `Rejected`, and `Cancelled`.
  Only `Approved` blocks availability; `Leave.blocks_availability` reflects
  this rule for future availability services.
- **PublicHoliday** is the centrally managed holiday calendar, unique by date.
  Brand-specific operation is controlled by `BrandProcess.holiday_operating`.

## Rosters and validation

- **Roster** is a monthly version with unique `(year, month, version)`, positive
  version, month 1–12, status `Draft`, `Validated`, `Published`, or
  `Superseded`, and optional generation/publication timestamps.
- **RosterEntry** stores one employee's daily row in a roster. Unique
  `(roster_id, employee_id, work_date)` enforces at most one entry per employee
  per day. `Assigned` entries require a BrandProcess; other supported statuses
  (`Weekly Off`, `Planned Leave`, `Public Holiday`, `Unassigned`) must have no
  BrandProcess.
- **ValidationIssue** belongs to a roster and may reference a roster entry. It
  stores an issue type, message, `Error`/`Warning` severity and resolution
  state. Issues are persisted records rather than a separate manually
  maintained conflict catalogue.

## Relationships

- Pod 1—many Employees; each Pod has one existing Employee as lead.
- Brand 1—many BrandProcesses; Process 1—many BrandProcesses.
- Employee many—many BrandProcesses through Assignment.
- Employee 1—many WeeklyOffs, Leaves, Assignments and RosterEntries.
- BrandProcess 1—many Assignments and RosterEntries; 1—many operating weekdays.
- Roster 1—many RosterEntries and ValidationIssues.
- RosterEntry 1—many ValidationIssues.

## Database constraints

- Unique business keys: employee code, Pod name, Brand name, Process code/name,
  BrandProcess pair, employee/weekday, holiday date, roster version,
  employee/BrandProcess/assignment start, and roster/employee/work date.
- Check constraints enforce positive staffing, valid weekdays, valid assignment
  and leave date ranges, roster month/year/version and statuses, entry
  status/BrandProcess consistency, and allowed leave/issue statuses.
- Assignment date-range overlap is intentionally not constrained. Multiple
  assignments are eligibility records; the roster-entry unique key controls
  actual daily scheduling capacity.

## Rules left to future services

- A WeeklyOff row makes that employee unavailable on that weekday; only
  approved Leave blocks dates; PublicHoliday behavior combines the central
  calendar with each BrandProcess's `holiday_operating` setting.
- Assignment eligibility uses inclusive date bounds and active state.
- Roster lifecycle transitions must be enforced by services. Editing a
  Validated roster returns it to Draft; a Published roster/version must not be
  silently overwritten. New versions preserve previous roster history.
- Publication is blocked by unresolved `Error` issues; `Warning` issues are
  non-blocking. The schema stores severity and resolution but does not perform
  publication decisions.
- Coverage gaps are emitted as validation issues and do not prevent creating a
  Draft roster. The schema does not generate rosters or calculate coverage.
- The schema does not require `ValidationIssue.roster_entry_id` to reference an
  entry from the same roster as `roster_id`; keep these references consistent
  in the future validation service.
