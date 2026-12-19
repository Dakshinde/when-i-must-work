# Product Decisions — When I Must Work

**Project:** When I Must Work — A Smart Workforce Roster Management System  
**Assessment:** Datastraw Technologies — AI/Tech Internship Assessment  
**Status:** Working decision record  
**Last updated:** 19 December 2026

This document records the product and business rules agreed for the MVP. It distinguishes confirmed decisions from assessment requirements and implementation recommendations.

---

## 1. Employee assignments and daily capacity

**Status: Confirmed**

1. An employee can have multiple brand-process assignments.
2. An employee can be scheduled for only one brand-process assignment per working day.
3. Multiple assignments represent responsibility, not simultaneous work.
4. The roster generator chooses which valid assignment the employee works on each day.
5. The validator must prevent an employee from being allocated to multiple assignments on the same day.
6. Shift timings and hourly capacity are outside the MVP.

**Note:** The one-assignment-per-day rule is an MVP simplification agreed for this project. It is not stated as an exact rule in the assessment.

## 2. Pod structure

**Status: Confirmed**

1. Every employee belongs to one active pod at a time.
2. Every pod has one designated pod lead.
3. The pod lead is an existing employee, not a separate employee type.
4. An employee cannot lead multiple pods in the MVP.
5. The Operations Manager can change an employee's pod membership.
6. Historical pod-membership tracking is not required for the MVP unless later needed to explain historical rosters.

## 3. Process catalogue

**Status: Confirmed**

Processes are reusable master categories. A process is created once and can be linked to multiple brands.

The initial process catalogue contains:

- Customer Support (CS)
- Abandoned Cart Conversions (ACC)
- Retention (RET)
- Non-Delivery Report Management (NDR)

The system should allow additional processes to be added later. Not every brand needs to use every process.

**Assessment context:** These four processes are explicitly named in the Datastraw assessment. The assessment also mentions other brand-specific operations.

## 4. Brand and process relationship

**Status: Confirmed**

1. A brand can have one or more processes.
2. A process can be linked to multiple brands.
3. Each brand-process combination has its own operating calendar.
4. Each brand-process combination has its own minimum staffing requirement.
5. A brand-process combination can be temporarily deactivated without deleting it or its historical roster data.
6. Different processes belonging to the same brand may follow different operating rules.

The brand-process combination is the unit used for staffing and coverage validation.

## 5. Employee assignments and validity period

**Status: Confirmed**

Each employee-to-brand-process assignment has:

- A start date.
- An optional end date.
- An active/inactive state as appropriate.

An empty end date means the assignment is ongoing.

The roster generator may use an assignment only when the roster date falls within that assignment's validity period. Ending an assignment must not delete historical roster records.

## 6. Employee availability

**Status: Confirmed**

The MVP supports:

- **Weekly offs:** Configurable per employee. Sunday is the common/default weekly off, but employees may have different weekly-off days.
- **Planned leaves:** Recorded by the Operations Manager for a date or date range.
- **Public holidays:** Maintained in a central company holiday calendar.

Comp-offs are excluded from the MVP.

Only approved planned leaves are considered unavailable time during roster generation. The MVP does not include an employee leave-request portal.

## 7. Leave management

**Status: Confirmed**

Only the Operations Manager can add, edit, approve, or cancel planned leaves in the MVP. Employees will not submit leave requests through the application.

## 8. Public holiday calendar

**Status: Confirmed**

1. The application uses one central Indian public holiday calendar for the MVP.
2. The Operations Manager maintains holiday names and dates.
3. Each brand-process independently defines whether it operates on public holidays.
4. A public holiday in the central calendar does not automatically mean every brand-process is closed.
5. State-specific holiday calendars are outside the initial MVP scope.

The sample dataset may use illustrative Indian holidays. It should not be presented as a complete official holiday list.

## 9. Monthly roster generation

**Status: Confirmed**

1. The Operations Manager selects a month and year.
2. The manager triggers roster generation.
3. The scheduling engine generates a monthly roster for the team.
4. The system validates employee availability, assignments, operating calendars and staffing coverage.
5. The manager reviews the generated roster.
6. The manager can manually edit assignments.
7. The system revalidates the roster after changes.

The scheduling engine will use deterministic Python rules. AI/ML-based scheduling is outside the MVP.

The generator must consider:

- Brand-process operating calendars.
- Assignment validity dates.
- Employee weekly offs.
- Approved planned leaves.
- Public holidays and each brand-process's holiday operating rule.
- Minimum staffing requirements.
- Employees with multiple brand-process assignments.
- The one-assignment-per-employee-per-day rule.

## 10. Unresolved coverage gaps

**Status: Confirmed**

The system should generate the roster even when some coverage requirements cannot be satisfied. It must flag unresolved gaps rather than silently treating them as covered.

For each gap, the system should identify:

- The affected brand.
- The affected process.
- The date.
- Required staffing.
- Available/assigned staffing.
- A clear reason where the system can determine one.

The Operations Manager is responsible for resolving gaps by changing staffing or assignments. The system's responsibility is to expose the issue and revalidate after changes.

## 11. Roster lifecycle

**Status: Confirmed**

The MVP uses four roster statuses:

| Status | Meaning |
|---|---|
| Draft | Generated or currently being edited |
| Validated | Validation has completed with no unresolved mandatory conflicts |
| Published | The manager has finalised the roster for operational use |
| Superseded | An older draft version replaced by a newly generated version |

A roster with unresolved mandatory conflicts cannot be marked Validated or Published.

If a manager edits a validated roster, it returns to Draft and must be validated again.


## 12. Manual roster editing

**Status: Confirmed**

1. The Operations Manager can change an employee's daily brand-process assignment.
2. A manual change can be saved even if it creates a scheduling conflict or coverage gap.
3. After a change, the roster is revalidated.
4. If mandatory conflicts remain, the roster is Draft and those issues are shown to the manager.
5. A roster with unresolved mandatory conflicts cannot be Validated or Published.

## 13. Roster regeneration and version history

**Status: Confirmed**

1. The first monthly roster generation creates Version 1 with Draft status.
2. Regenerating a month creates a new roster version with an incremented version number.
3. The previous draft is retained in the database and marked as Superseded.
4. Previous manual edits are not automatically carried into the newly generated version.
5. Published rosters are never silently overwritten.
6. Generating a new version after publication requires an explicit manager action.
7. Superseded rosters and their entries remain available for historical reference.
8. Each roster version must be identifiable by its month, year and version number.

Superseding a roster must never physically delete the previous roster or its entries.

## 14. Weekly-off allocation

**Status: Confirmed**

1. The scheduling engine handles weekly-off allocation during monthly roster generation.
2. It must respect each employee's configured weekly-off rule; Sunday is the common/default day, not a universal assumption.
3. It should try to maintain required brand-process coverage while applying those rules.
4. It must not silently override an employee's weekly off to hide a coverage gap.
5. If the rules cannot all be satisfied, the system flags the resulting gap for the Operations Manager.

## 15. Minimum staffing

**Status: Confirmed — MVP simplification**

1. Each active brand-process combination has one fixed minimum staffing number.
2. That number applies on every day the brand-process is operating.
3. Different staffing numbers by weekday, weekend or individual date are excluded from the MVP.

**Assessment trade-off:** The assessment mentions minimum staffing requirements on specific days. The fixed minimum is a deliberate MVP simplification and should be documented as a limitation.

## 16. Scheduling employees with multiple assignments

**Status: Confirmed — simplified approach**

1. The generator considers employees who are available and have a valid assignment on that date.
2. It assigns each employee to no more than one brand-process per day.
3. It allocates available employees to operating brand-process combinations that still need coverage.
4. The initial scheduler will use straightforward, deterministic rules; complex priority scoring and optimisation are out of scope.
5. Any remaining coverage gaps are reported for the Operations Manager to resolve.

---

# Remaining product decisions

These topics are intentionally deferred until the basic data model and first working flow are established. They are not blockers to beginning implementation.

| Topic | Current direction |
|---|---|
| Dashboard and views | Proposed: one operations dashboard with today's employee roster, coverage indicators and filters/views for company, pod, brand, process and employee. Finalise during UI design. |
| Historical records | Preserve published rosters and roster entries; decide the minimum edit/audit history needed during data modelling. |
| Final data model | Define entities, fields, relationships and constraints before implementing database models. |

## Agreed product direction

- Primary user: Operations Manager.
- Primary dashboard view: employee-wise list of who is working today.
- Other required perspectives: company-wide, pod-wise, brand-wise, process-wise and individual employee views.
- The application manages workforce schedules; it does not perform customer support, sales conversion, retention outreach or delivery operations itself.
- Reliable scheduling, validation and clear conflict reporting take priority over visual polish and optional AI features.

## Assessment requirements versus project decisions

The Datastraw assessment explicitly requires support for multiple brands, processes, pods and pod leads; employee assignments across brands/processes; client-specific operating calendars; minimum staffing; employee availability; monthly roster generation; conflict detection; manual changes and validation; and multiple roster views.

Some rules in this document are implementation/product decisions made to keep the MVP clear and achievable. In particular, the one-assignment-per-employee-per-day rule, one active pod per employee, central Indian holiday calendar, manager-only leave entry and three-status roster lifecycle are project decisions, not verbatim mandates from the assessment.

---

**Working rule:** When a new decision is agreed, update this document. If a confirmed decision changes, revise it here rather than allowing conflicting rules to remain in the project documentation.
