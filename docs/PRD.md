# Product Requirements Document (PRD)
## When I Must Work — Smart Workforce Roster Management System

**Status:** Draft for review  
**Audience:** Project owner, implementation assistants, reviewers and assessment evaluators  
**Source of truth:** Datastraw internship assessment and the approved Project Brief

## 1. Purpose

Define the user-facing capabilities and expected behaviour of the MVP. This document describes what the system must do; implementation details belong in `TECHNICAL_DESIGN.md` and `API_SPEC.md`.

## 2. Problem and outcome

Operations managers need to coordinate employees across brands and processes while accounting for demand calendars and employee unavailability. The product should reduce manual roster effort and make staffing shortages visible before a roster is treated as valid.

## 3. Users and primary use case

**Primary user:** Operations manager.

**Primary use case:** A manager configures workforce data and rules, selects a month, generates a roster, reviews the schedule and any coverage gaps, makes changes where appropriate, and revalidates.

## 4. Functional requirements

Priority labels: **P0** = required for MVP; **P1** = useful if time permits.

### 4.1 Workforce configuration
- **FR-01 (P0):** The manager can create, view, update and deactivate employee records.
- **FR-02 (P0):** The manager can create, view, update and deactivate pods.
- **FR-03 (P0):** The manager can create, view, update and deactivate brands.
- **FR-04 (P0):** The manager can create, view, update and deactivate operational processes.
- **FR-05 (P0):** The manager can assign an employee to one or more brand/process combinations.
- **FR-06 (P0):** The manager can inspect the assignments relevant to an employee, brand or process.

### 4.2 Operating requirements
- **FR-07 (P0):** The manager can configure whether a brand/process operates every day, every day except configured holidays, or on selected weekdays with configured holiday exceptions.
- **FR-08 (P0):** The manager can set a minimum required headcount for a brand/process on operating dates.
- **FR-09 (P0):** The system treats each brand/process combination as a separate coverage requirement. Different processes under the same brand may have different calendars and staffing requirements.

### 4.3 Employee availability
- **FR-10 (P0):** The manager can record employee weekly-off patterns.
- **FR-11 (P0):** The manager can record date-specific leave and comp-off/unavailable dates.
- **FR-12 (P0):** The system can represent public holidays and distinguish a brand/process closure from an employee's personal weekly off.
- **FR-13 (P0):** The roster generator must not schedule an employee on a date when that employee is unavailable.

### 4.4 Roster generation and validation
- **FR-14 (P0):** The manager can select a month and request a monthly roster.
- **FR-15 (P0):** The generator considers active assignments, operating calendars, minimum staffing and employee availability.
- **FR-16 (P0):** The system creates roster entries only for eligible employee assignments and dates.
- **FR-17 (P0):** The validator checks coverage for every operating brand/process/date combination in the selected month.
- **FR-18 (P0):** A coverage gap is reported when the number of scheduled eligible employees is below the required headcount.
- **FR-19 (P0):** Validation results identify the date, brand, process, required headcount, scheduled headcount and shortage.
- **FR-20 (P0):** The system must not label a roster as valid when required coverage gaps or hard scheduling conflicts remain.
- **FR-21 (P0):** A manager can edit roster assignments and run validation again.
- **FR-22 (P0):** A change to employee availability or assignments must make the affected roster require revalidation; stale validation must not be presented as current.

### 4.5 Schedule views
- **FR-23 (P0):** The manager can view the schedule by employee.
- **FR-24 (P0):** The manager can filter the schedule by date/month, pod, brand and process.
- **FR-25 (P0):** The default dashboard view shows today's employee-wise schedule.
- **FR-26 (P0):** The dashboard shows relevant unavailable statuses and outstanding coverage gaps.
- **FR-27 (P1):** The manager can switch to grouped brand/process or pod views.
- **FR-28 (P1):** The manager can export a roster (e.g. CSV) if time permits.

## 5. Business rules

1. Coverage is evaluated at **brand + process + date** granularity.
2. A brand's operating calendar and an employee's availability are different concepts.
3. A process can have a different calendar from another process under the same brand.
4. Employees may have multiple active assignments.
5. Only employees assigned to the relevant brand/process and available on that date count toward its coverage, unless a manager explicitly changes the assignment.
6. Weekly-off rules are configurable; a one-day-per-week pattern may be used in sample data but must not be hard-coded as a universal assessment rule.
7. A closed operating day does not automatically count as an employee weekly off.
8. The generator must surface infeasible demand, including a single assigned employee being unavailable on a day when the process still operates.
9. Cross-brand temporary reassignment is not automatic in the MVP. Any proposed reassignment must be manager-controlled.
10. Sample data may be fictional and assumptions must be documented.

## 6. Non-functional requirements

- **NFR-01 Reliability:** The same inputs and rules should produce the same result (deterministic generation).
- **NFR-02 Correctness:** Coverage validation must be independently testable and must not rely on frontend calculations.
- **NFR-03 Data integrity:** Foreign keys and database constraints should protect relationships and prevent invalid references.
- **NFR-04 Maintainability:** Keep API routing, business services and persistence concerns separate.
- **NFR-05 Usability:** Managers should be able to identify today's schedule and unresolved gaps quickly.
- **NFR-06 Security:** Secrets must be stored in environment variables, not committed. Validate inputs and use parameterised ORM/database operations.
- **NFR-07 Demonstrability:** Include seed data and a repeatable local setup/deployment path.
- **NFR-08 Responsiveness:** Core roster views should remain usable on common laptop and tablet widths; mobile refinement is secondary.

## 7. MVP acceptance criteria

The MVP is acceptable when a manager can:
1. Create or load employees, pods, brands, processes and assignments.
2. Configure at least two distinct brand/process operating patterns and staffing requirements.
3. Record employee weekly offs and date-specific unavailability.
4. Generate a selected month's roster.
5. See that unavailable employees are not scheduled.
6. See coverage gaps for dates where scheduled staffing is below demand.
7. Edit a roster entry and revalidate the roster.
8. View today's schedule as an employee-wise list and filter the roster by pod, brand and process.
9. Run the documented automated tests and follow the README setup steps.

## 8. Assumptions and open decisions

- Initial release is manager-operated; authentication and fine-grained roles are not yet defined by the assessment and should not delay the scheduling MVP.
- Shift start/end times are outside initial scope; roster entries represent a work assignment for a calendar date.
- Minimum staffing is a headcount per brand/process/date, initially constant for a configured operating pattern unless an explicit date override is later required.
- Exact treatment of public holidays (global vs brand-specific) must be settled in technical design; the data model should allow explicit holiday scope.
- Fairness optimisation, preferences and maximum consecutive working days are deferred unless assessment time remains.
