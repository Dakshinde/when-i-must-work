# Database conventions

These conventions apply to new backend models and migrations. They do not create
domain tables by themselves.

## Identifiers and names

- Use PostgreSQL `INTEGER` primary keys for the MVP. They are compact and fit
  the current single-application API. Do not mix integer and UUID primary keys.
- Name foreign-key columns `<referenced_entity>_id` (for example,
  `employee_id`).
- Use explicit SQLAlchemy relationships with typed `Mapped[...]` declarations
  and matching `back_populates` on both sides. Specify `foreign_keys` where a
  model has multiple paths to the same table. Avoid delete cascades for records
  referenced by historical rosters.

## Timestamps, dates and time zones

- Use `created_at` and `updated_at` on mutable entities. Use PostgreSQL
  `TIMESTAMP WITH TIME ZONE` (`DateTime(timezone=True)`) with UTC values and a
  server-side `now()` default. Update `updated_at` on successful changes.
- Scheduling concepts are calendar dates, so use PostgreSQL `DATE` for roster
  dates, leave bounds, weekly-off effective dates, and holidays. Do not convert
  these through a timezone.
- Store instants in UTC; convert to the configured display timezone (currently
  Asia/Kolkata) at the API/UI boundary.

## Active records and transactions

- Use `is_active` for catalog/workforce records that must be deactivated while
  retaining history. Do not delete brands, processes, BrandProcesses,
  employees, assignments or roster rows that historical rosters reference.
- A service method owns its transaction. Repositories flush and query but do
  not commit. Commit the complete use case atomically; roll it back on errors.
  Route handlers should not manage partial commits.

## Constraint naming

Use a SQLAlchemy `MetaData.naming_convention` consistently for all new models:

| Kind | Pattern |
|---|---|
| Primary key | `pk_%(table_name)s` |
| Foreign key | `fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s` |
| Unique | `uq_%(table_name)s_%(column_0_N_name)s` |
| Check | `ck_%(table_name)s_%(constraint_name)s` |
| Index | `ix_%(table_name)s_%(column_0_N_name)s` |

Use explicit readable names for multi-column constraints and indexes when the
default convention would be ambiguous or exceed PostgreSQL's identifier limit.
All checks, unique constraints and foreign keys must be PostgreSQL-compatible;
date-range overlap rules that cannot be represented portably may use
PostgreSQL-specific exclusion constraints only when deliberately adopted.
