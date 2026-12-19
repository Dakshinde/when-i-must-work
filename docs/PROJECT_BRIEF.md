# When I Must Work
## A Smart Workforce Roster Management System

**Project type:** Full-stack web application  
**Context:** Datastraw Technologies internship technical assessment  
**Status:** Project initiation / baseline draft  
**Stack:** React, Tailwind CSS, FastAPI, PostgreSQL, SQLAlchemy, Pytest

## 1. Overview

When I Must Work is a workforce roster management platform for operations managers who coordinate employees across multiple D2C brands, operational processes and pods. It centralises workforce information, operating requirements and employee availability; generates monthly rosters; and identifies staffing gaps and scheduling conflicts.

Its purpose is workforce scheduling and coverage visibility. It is not a customer-support inbox, CRM, order-management or ticketing product.

## 2. Problem

Datastraw supports multiple brands and operational processes. Employees may be assigned to more than one brand or process, while some brand/process combinations depend on one dedicated employee and others require multiple employees. Managers must account for different operating calendars, minimum staffing levels, weekly offs, holidays, leave and comp-offs. Manual scheduling makes it difficult to maintain coverage and detect conflicts, especially when availability changes.

The system must not silently create or present an invalid roster as valid. It must identify dates and brand/process combinations where demand cannot be met.

## 3. Product vision

Give operations managers one dependable place to plan, review and validate workforce schedules across brands and processes.

**Tagline:** The right people, on the right days, for every operation.

## 4. Users

- **Operations manager (primary):** configures workforce requirements, generates and edits rosters, reviews coverage gaps.
- **Pod lead (secondary):** reviews schedules and availability for a pod; detailed permissions are not part of the initial MVP.
- **Employee (secondary):** needs visibility into their own schedule; employee self-service is not part of the initial MVP.

The initial MVP prioritises the manager workflow.

## 5. Objectives

1. Maintain employees, pods, brands, processes and assignments.
2. Configure operating calendars and minimum staffing at brand/process level.
3. Record employee availability, including weekly offs, leave, holidays and comp-offs.
4. Generate monthly rosters using explicit, deterministic rules.
5. Validate required coverage for each brand + process + date.
6. Explain and surface coverage gaps and scheduling conflicts.
7. Allow a manager to edit a roster and run validation again.
8. Provide company, pod, brand, process and employee schedule views.

## 6. Main workflow

Configure workforce data → define brand/process operating requirements → record availability → select a month → generate a roster → validate → review/edit → revalidate → mark the roster reviewed/published (minimal status only if time permits).

## 7. Primary dashboard direction

The default dashboard view is an **employee-wise list of today's schedule**. It should show who is scheduled, their brand/process assignment and their availability/status. Coverage gaps should be visible as supporting alerts because showing who is working is not itself proof that minimum staffing is met.

## 8. MVP boundary

**Included:** workforce records; pods; brands; processes; assignments; brand/process calendars and minimum staffing; employee availability; monthly roster generation; coverage validation; manual edits; revalidation; schedule filters/views.

**Excluded initially:** ticket/customer conversation handling; CRM and order management; payroll/HR integrations; advanced optimisation or ML/LLM scheduling; complex approval/notification workflows; shift-time management; advanced analytics; automatic cross-brand reassignment without manager approval.

## 9. Technology direction

- Frontend: React + Vite + Tailwind CSS.
- Backend: Python + FastAPI.
- Database: PostgreSQL.
- ORM: SQLAlchemy.
- Tests: Pytest (and HTTPX for API tests).
- Version control: Git/GitHub.

The frontend and backend are separate applications communicating through HTTP APIs.

## 10. Success criteria

The MVP can be demonstrated with realistic fictional data representing 30+ employees, multiple pods, brands and processes; generate a monthly roster; account for availability and operating calendars; identify unmet staffing requirements; support a manual change and revalidation; and expose useful schedule views. The deployed app, repository, setup instructions and assessment reasoning must be understandable to an evaluator.

## 11. Delivery principles

Prioritise correctness of scheduling and conflict detection over visual polish. Use deterministic, testable business logic. Make assumptions explicit. Build incrementally and review AI-generated code rather than accepting it without tests.
