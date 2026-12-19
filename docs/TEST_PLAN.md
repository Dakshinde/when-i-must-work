# Test Plan
## When I Must Work

**Status:** Initial MVP test strategy

## 1. Objectives

Verify that workforce data is stored consistently, roster generation respects assignments and availability, coverage validation detects shortages accurately, and API/UI flows communicate the results clearly.

## 2. Test levels

- **Unit tests:** calendar evaluation, employee availability, eligibility, generator tie-breaking and coverage validator.
- **Integration tests:** FastAPI endpoints with a test PostgreSQL database or isolated test database; repository and transaction behaviour.
- **End-to-end/manual tests:** manager workflow from configuration through generation, editing and revalidation.
- **Regression tests:** every discovered scheduling bug becomes a repeatable test.

## 3. Core scheduling test scenarios

| ID | Scenario | Expected result |
|---|---|---|
| SCH-01 | Brand/process is open every day | Demand exists for every date in the period |
| SCH-02 | Brand/process is closed on Sunday | No demand is created for Sunday for that pair |
| SCH-03 | Two processes under one brand have different calendars | Each process follows its own calendar |
| SCH-04 | Employee has an assignment and is available | Employee is eligible for that pair/date |
| SCH-05 | Employee is on weekly off | Employee is not scheduled that date |
| SCH-06 | Employee has approved leave or comp-off | Employee is not scheduled that date |
| SCH-07 | Only assigned employee is unavailable on an operating day | Coverage gap is reported; no fake replacement is created |
| SCH-08 | Required headcount is two but only one eligible employee exists | Shortage of one is reported |
| SCH-09 | Required headcount is met | No coverage-gap issue for that requirement/date |
| SCH-10 | Employee is not assigned to a pair | Employee is not eligible; invalid manual assignment is flagged |
| SCH-11 | Same employee appears twice for same pair/date | Duplicate/conflict is rejected or reported |
| SCH-12 | Same employee is allocated to multiple pairs on one date | Behaviour follows the explicitly approved capacity rule |
| SCH-13 | Identical inputs are generated twice | Deterministic result, subject to documented versioning behaviour |
| SCH-14 | Availability changes after generation | Roster validation becomes stale; revalidation detects impact |
| SCH-15 | Manager edits an entry | Change is persisted and validation must be rerun |

## 4. API tests

- Health endpoint reports database connectivity and handles database outage safely.
- Create/read/update employee, pod, brand, process and assignment.
- Reject invalid foreign keys and invalid dates.
- Generate roster with valid year/month; reject invalid month values.
- Return roster entries and filters correctly.
- Return structured coverage issues.
- Mark validation stale after roster/source changes.
- Ensure errors do not expose credentials or internal stack traces.

## 5. Data integrity tests

- Unique employee code and unique brand/process pair.
- Required foreign keys exist.
- Minimum staffing is positive.
- Assignment end date is not earlier than start date.
- Duplicate roster entries are prevented.
- Deactivated entities are not silently treated as active resources.

## 6. Frontend acceptance checks

- Today's employee-wise schedule loads and displays brand/process assignments.
- Unavailable status is distinguishable from scheduled status.
- Filters by pod, brand and process work together.
- Coverage gaps are visible and link to relevant roster/date details.
- Loading, empty and API-error states are understandable.
- After editing, the UI does not show an old validation result as current.

## 7. Sample-data scenarios

Seed fictional data with at least 30 employees, multiple pods, brands and processes; a mix of single-employee and multi-employee coverage; employees assigned to multiple brands/processes; distinct operating calendars; weekly offs; leave; comp-offs; and at least one intentional coverage-gap case. Clearly label all sample data as fictional.

## 8. Definition of done

A P0 feature is done when its acceptance behaviour is implemented, automated tests cover its critical rules, errors are handled, the feature is manually exercised through the UI/API, and documentation is updated. The roster generator and validator cannot be considered done based only on a successful happy-path demo.
