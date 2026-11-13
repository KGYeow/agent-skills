# Data Modelling and Normalization

## Modelling process
1. **Gather requirements:** entities users talk about, the facts recorded, rules that must always hold, volumes, retention/audit needs, reporting needs, integration points.
2. **Conceptual model:** entities and relationships in business terms (no keys/types). Confirm vocabulary with users.
3. **Logical model:** attributes, keys, cardinality and optionality, normalised to the target level, independent of provider.
4. **Physical model:** provider-specific types, constraints, indexes, partitioning, naming, schemas, storage.
5. **Validate** with sample data and key queries/transactions: can every important question be answered and every important rule enforced?
6. **Document:** ERD plus a short data dictionary for meanings that are not obvious.
Translate requirements into the simplest design that enforces the rules; do not model speculative features.

## Core concepts
- **Entity / table:** a thing the business tracks. **Attribute / column:** a fact about it. **Row:** one instance.
- **Candidate key:** a minimal set of columns uniquely identifying a row. **Primary key:** the chosen candidate key (one per table). **Alternate key:** other candidate keys, enforced with UNIQUE.
- **Composite key:** multiple columns (common in junction tables).
- **Natural key:** meaningful business identifier (e.g. ISO country code, email). Pros: meaningful, already unique. Cons: can change, be reused, be sensitive, or be wider. Use when stable and immutable (codes, standards).
- **Surrogate key:** system-generated meaningless identifier (identity/sequence/UUID). Pros: stable, compact, simple joins. Cons: needs a separate unique constraint on the natural/business key; meaningless in reports. Common default for entity tables; always still enforce natural-key uniqueness.
- **Key type trade-offs:**
  - Integer identity/sequence: compact, ordered, good clustered/PK locality; guessable and awkward to merge across systems.
  - UUID/GUID: globally unique, can be generated client-side or offline; larger, random values fragment B-tree indexes (mitigate with sequential variants: UUIDv7, `NEWSEQUENTIALID()`, ULID; verify support); do not expose sequential keys when enumeration is a risk.
- **Foreign key:** column(s) referencing a parent key; enforces referential integrity. Choose ON DELETE/UPDATE behaviour deliberately: `NO ACTION/RESTRICT` (default safe), `CASCADE` (only when child lifecycle is truly owned by parent), `SET NULL`/`SET DEFAULT` where meaningful. Beware cascade chains and multiple cascade paths (SQL Server restricts them).
- **Index foreign key columns** used for joins/deletes in most RDBMS (SQL Server, PostgreSQL, Oracle, and MySQL/InnoDB creates one automatically) unless proven unnecessary; unindexed FKs cause scans and lock escalation on parent deletes.
- **Optional vs mandatory relationships:** nullable foreign key = optional; NOT NULL = mandatory. A mandatory-on-both-sides relationship usually indicates a single entity or needs deferred constraints.

## Relationships
| Cardinality | Implementation |
|---|---|
| One-to-many | FK on the "many" side referencing the "one" |
| One-to-one | FK with UNIQUE (or shared primary key) on the dependent side; ask if it should be one table instead (valid splits: optional/rare data, security separation, large columns, subtype) |
| Many-to-many | Junction (associative) table with FKs to both; composite PK (or surrogate PK + unique pair); extra attributes belong to the relationship (quantity, role, valid dates) |
| Self-referencing | FK to same table (parent_id) for hierarchies |
| Subtype/supertype (inheritance) | Single table (nullable columns + discriminator), table per subtype with shared PK, or table per concrete type; choose by query patterns and NULL/constraint complexity |
| Polymorphic association (type + id) | Cannot be enforced by a foreign key; prefer separate FK columns/junction tables per target, or document risks |

## Normalization
Goal: store each fact once to prevent update, insert and delete anomalies and to make integrity enforceable. Normal forms are cumulative.

**Functional dependency:** A -> B means each value of A determines exactly one value of B. **Partial dependency:** a non-key attribute depends on part of a composite key. **Transitive dependency:** non-key attribute depends on another non-key attribute.

| Form | Rule | Typical violation and fix |
|---|---|---|
| **1NF** | Atomic values, no repeating groups or arrays-in-a-cell, rows distinguishable (a key exists) | `phone1, phone2, phone3` or comma-separated lists -> child table of phones |
| **2NF** | 1NF and no partial dependency on part of a composite key | OrderLine(order_id, product_id, product_name): product_name depends only on product_id -> move to Product |
| **3NF** | 2NF and no transitive dependencies; every non-key attribute depends on "the key, the whole key, and nothing but the key" | Employee(emp_id, dept_id, dept_name) -> Department(dept_id, dept_name) |
| **BCNF** | Every determinant is a candidate key | Table where a non-key attribute determines part of a key (e.g. teacher determines course while key is student+course) -> decompose |
| **4NF** | No non-trivial multi-valued dependencies (independent multi-valued facts about a key stored together) | Employee with independent skills and languages in one table -> separate tables |
| **5NF** | No join dependencies not implied by candidate keys (rare; decomposes into smaller tables that rejoin losslessly) | Ternary relationships that really are three binary ones |

Practice: design to 3NF/BCNF by default for OLTP; look for 4NF/5NF issues when modelling independent multi-valued facts and ternary relationships. Higher forms are about correctness of unusual structures, not routine.

### Anomalies
- **Update anomaly:** same fact stored in several rows must be updated everywhere.
- **Insert anomaly:** cannot record a fact without an unrelated fact (cannot add a department until it has an employee).
- **Delete anomaly:** deleting one fact destroys another (deleting the last employee deletes the department).

### When denormalization is appropriate (Context-dependent)
- Read-heavy workloads where joins are proven expensive.
- Reporting/analytics (star schema, wide reporting tables).
- Precomputed summaries/aggregates (materialized views, summary tables).
- Snapshotting values that must not change with their source (price at order time, address at invoice time). This is historical fact capture, not denormalization abuse.
- Specific, measured access patterns; NoSQL/document aggregates.

**Rules:** normalise first; denormalise deliberately with evidence; keep one authoritative source; make redundant copies derivable and maintained by a trusted mechanism (constraint, trigger, job, materialized view, generated column), document it, and test consistency. Trade-offs: faster reads vs write cost, storage, risk of inconsistency, more complex changes.

## Analytical modelling
- **Star schema:** central **fact** table(s) (measurable events at a declared grain: sales line, shipment, login) with foreign keys to **dimension** tables (date, customer, product, location) that hold descriptive attributes, denormalised for easy slicing.
- **Snowflake schema:** dimensions normalised into sub-dimensions; saves storage and eases maintenance but adds joins and complexity. Prefer star unless needed.
- **Grain first:** declare exactly what one fact row represents; keep one grain per fact table.
- **Fact types:** transactional, periodic snapshot, accumulating snapshot, factless (events/coverage). Measures: additive, semi-additive (balances), non-additive (ratios; store components).
- **Conformed dimensions** shared across facts enable cross-process analysis. Include a proper **date dimension**. Use **surrogate keys** in dimensions; handle unknown/not-applicable members with explicit rows rather than NULL keys.
- **Slowly Changing Dimensions:** Type 0 (fixed), Type 1 (overwrite, no history), Type 2 (new row with effective_from/to and current flag; most common for history), Type 3 (previous-value column), Type 4 (history table), Type 6 (hybrid). Choose per attribute by reporting needs.
- **Data marts** are subject-oriented subsets for a department/process; **data warehouse** integrates them. Staging layer -> core/warehouse -> marts is a common flow; ELT within the platform is common.
- **Data vault / lakehouse** are alternatives for large integration scenarios; use only when scale or auditability justifies.
- Source databases feeding BI (including Power BI) benefit from stable keys, change tracking columns, clean reporting views, and documented grain. Report modelling itself belongs to the BI skill.

## Event and temporal modelling
- **Event-oriented (append-only):** record immutable facts (what, when, who); derive current state; excellent audit; need projections for reads.
- **Temporal data:** valid-time vs transaction-time; use effective-dated rows (`valid_from`, `valid_to`) with non-overlapping constraints (exclusion constraints in PostgreSQL, application/trigger checks elsewhere) or native temporal tables (SQL Server system-versioned temporal tables; Oracle flashback archive; MariaDB system-versioned tables; verify support).
- **Audit trails:** who/when/what-changed via triggers, temporal tables, CDC/change tracking, or application-level audit tables; decide on retention and tamper resistance.
- **Soft delete:** `is_deleted`/`deleted_at` keeps history but complicates uniqueness (use filtered/partial unique indexes), every query (must filter), and foreign keys; weigh against archive tables or temporal history.

## Hierarchical data
| Pattern | Pros | Cons | Fit |
|---|---|---|---|
| Adjacency list (`parent_id`) | Simple, FK-enforced | Subtree queries need recursive CTEs | Default; shallow-to-moderate trees; recursive CTEs are widely supported |
| Materialized path (`/1/4/9/`) | Fast subtree via prefix | Updates on move; length limits | Read-heavy trees |
| Nested sets | Fast subtree/read | Expensive writes | Rarely changing trees |
| Closure table | Flexible ancestor queries, easy moves | Extra table and maintenance | Large or frequently queried hierarchies |
| Native types (SQL Server `hierarchyid`, PostgreSQL `ltree`, Oracle `CONNECT BY`) | Optimised | Provider-specific | When portability is not required |

## JSON and semi-structured data
- Use for genuinely variable or opaque payloads, external API responses, or sparse attributes; not as a substitute for modelling core relational data.
- Keep identifying, filtered, joined and constrained attributes as real columns. Promote frequently queried JSON paths to generated/computed columns and index them (or use GIN on PostgreSQL JSONB).
- Add validation (`CHECK ISJSON(...)` in SQL Server, JSON schema checks, `jsonb` typing in PostgreSQL, JSON type in MySQL) and document structure/versioning.
- Test query performance and partial update behaviour per provider.
- EAV (entity-attribute-value) generic tables are an anti-pattern for most cases (no type safety, poor queries); consider sparse columns, JSON, or subtype tables.

## Naming conventions
**Rule 1: follow the existing project's convention.** Do not impose a new one on an established database without agreement; consistency matters more than which convention.

When designing new (or no convention exists):
- Choose one case style and keep it: `snake_case` is portable (works unquoted in PostgreSQL, MySQL, SQLite, Oracle which fold case); PascalCase is common in SQL Server/.NET shops. Avoid quoted mixed-case identifiers where the provider folds case (PostgreSQL folds to lower, Oracle to upper), avoid spaces and reserved words, and avoid non-ASCII.
- Names are meaningful, pronounceable and domain-based; avoid cryptic abbreviations (`cust_nm`); abbreviate only common standard ones consistently.
- Singular or plural table names: pick one and keep it (singular entity names are common; plural also common). Do not mix.
- Do not prefix tables with `tbl`/views with `vw` unless the project does; prefer schemas for grouping.
- Columns: no repeating table name unnecessarily, except for keys. Key naming: PK `id` or `<entity>_id`; FK column named like the referenced key (`customer_id`). Booleans: `is_`, `has_`. Dates: `_date`/`_at`/`_on` consistently; units in names when ambiguous (`weight_kg`, `amount_cents`).
- Constraints and indexes get explicit, predictable names (so migrations and errors are readable), e.g. `pk_<table>`, `fk_<child>_<parent>[_<column>]`, `uq_<table>_<columns>`, `ck_<table>_<rule>`, `df_<table>_<column>`, `ix_<table>_<columns>`. Use whatever the project already uses.
- Procedures/functions: verb + object (`get_customer_orders`) or the project's prefix; avoid the reserved `sp_` prefix in SQL Server (system lookup overhead and ambiguity).
- Schemas by bounded context or purpose (`sales`, `hr`, `staging`, `audit`, `reporting`).
- Respect provider limits: identifier length (Oracle 128 bytes in 12.2+, older 30; PostgreSQL 63; MySQL 64; SQL Server 128).
- Avoid tying names to implementation details that will change (`new_`, `temp_`, `v2` in permanent objects).

## Modelling quality checklist
Every table has a primary key; natural keys also unique; relationships have FKs with deliberate actions; NOT NULL by default (nullable only when absence is meaningful); types sized to the domain; check constraints for domain rules; no repeating groups; no derived data stored without a maintenance mechanism; audit and soft-delete decisions made; names consistent; ERD and key decisions documented.
