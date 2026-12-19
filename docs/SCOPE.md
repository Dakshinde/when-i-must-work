# MVP Scope and Boundaries
## When I Must Work

**Status:** Draft baseline

## 1. In scope (must deliver)

| Area | MVP capability | Priority |
|---|---|---|
| Employees | Create, edit, view, deactivate employees | P0 |
| Pods | Maintain pods and pod membership | P0 |
| Brands | Maintain brands | P0 |
| Processes | Maintain operational process catalogue | P0 |
| Assignments | Map employees to brand/process pairs | P0 |
| Demand rules | Operating calendar and minimum headcount per brand/process | P0 |
| Availability | Weekly-off pattern, leave and comp-off dates | P0 |
| Roster | Generate a monthly roster | P0 |
| Validation | Detect and explain coverage gaps/conflicts | P0 |
| Editing | Manually adjust entries and revalidate | P0 |
| Views | Employee-wise schedule with pod/brand/process filters | P0 |
| Sample data | Fictional dataset representing 30+ employees and varied staffing patterns | P0 |

## 2. Out of scope for initial MVP

- Customer support ticketing, inboxes, conversations or channel routing.
- CRM, order management, sales or customer records.
- Payroll, attendance punching, biometric devices or HRIS integrations.
- Shift-time planning, breaks, time tracking or overtime calculations.
- ML/LLM-based roster generation or opaque optimisation.
- Automatic cross-brand transfers or unapproved employee substitutions.
- Advanced fairness scoring, preferences and complex consecutive-day constraints.
- Notifications, multi-step approvals and complex role-based access control.
- Advanced analytics and forecasting.

## 3. Explicit boundaries

- The product answers **who is scheduled, where, and whether required staffing is covered**. It does not manage the customer work itself.
- The primary scheduling unit is a brand/process/date requirement.
- A brand/process being closed is not equivalent to an employee taking a weekly off.
- A roster may be generated even when infeasible requirements exist, but it must be marked with gaps/conflicts and must not be represented as fully valid.

## 4. Time-boxed priorities

1. Correct data model and sample data.
2. Deterministic roster generation.
3. Independent coverage validator and useful conflict details.
4. Manual editing and revalidation.
5. Core manager views and visual polish.
6. Optional export or replacement suggestions only after P0 acceptance criteria pass.

## 5. De-scope rule

If time is limited, defer P1 items and visual refinements before compromising roster correctness, availability handling or conflict detection.
