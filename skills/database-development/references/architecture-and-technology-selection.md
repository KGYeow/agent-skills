# Architecture and Technology Selection

Choose from requirements, not fashion. A well-designed relational database handles most
business applications. Add complexity only when a measured or clearly foreseeable requirement
demands it, and state the operational cost.

## Selecting a database technology
Evaluate: data structure and relationships, query/access patterns, consistency needs, transaction needs, volume and growth, latency, availability targets, team skills, existing platform, licensing, hosting, compliance, operational burden.

| Category | Examples | Strengths | Limitations | Typical fit |
|---|---|---|---|---|
| **Relational (RDBMS)** | SQL Server, PostgreSQL, MySQL, MariaDB, Oracle, SQLite | Integrity, joins, ACID transactions, mature tooling, flexible ad hoc queries | Horizontal write scaling is harder; rigid schema changes need migration | Business systems, transactional apps, reporting, most default cases |
| **Document** | MongoDB, Couchbase, Cosmos DB (document API) | Flexible schema, aggregate-shaped data read as a unit, easy nesting | Cross-document relationships/transactions and joins are weaker or costlier; consistency and duplicated data must be managed | Content, catalogues, event payloads, variable attributes accessed by aggregate |
| **Key-value** | Redis, DynamoDB, Memcached | Very low latency, simple scale-out, caching, sessions, counters | Limited querying; modelling around access patterns | Caching, sessions, rate limits, queues, leaderboards |
| **Wide-column** | Cassandra, ScyllaDB, HBase | Massive write throughput, linear scale, multi-region | Query-first modelling, limited joins/ad hoc queries, eventual consistency trade-offs | Time series, telemetry, very high ingestion |
| **Graph** | Neo4j, Neptune, Cosmos DB (Gremlin) | Deep relationship traversal, path queries | Not for bulk tabular analytics; niche skills | Recommendation, fraud rings, network/knowledge graphs |
| **Search** | Elasticsearch, OpenSearch, Solr | Full-text, relevance, faceting | Not a system of record; eventual consistency | Search features alongside a primary store |
| **Time-series** | TimescaleDB, InfluxDB, ClickHouse (analytics), partitioned RDBMS | Efficient ingestion, retention, downsampling | Specialised | Metrics, IoT, logs |
| **Analytical / columnar** | ClickHouse, Snowflake, BigQuery, Synapse, Redshift, columnstore indexes | Fast scans/aggregations over large data | Poor for row-level OLTP | Warehousing, BI |
| **Vector** | pgvector, dedicated vector stores | Similarity search over embeddings | Evolving; verify maturity | Semantic search, retrieval |

Rules:
- Default to a relational database unless requirements point elsewhere. Modern RDBMS support JSON, full-text, spatial and time-series-style needs well enough for many cases.
- "Scalable" or "modern" is not a reason. Document the access pattern or constraint that justifies a different store.
- Polyglot persistence (several stores) increases consistency, operations and skills burden; keep one system of record and treat others as derived (cache, search index, analytics) where possible.
- NoSQL stores are normally modelled around access patterns, with deliberate duplication; do not port a normalised relational schema unchanged.

## Workload types
| Workload | Characteristics | Design implications |
|---|---|---|
| **OLTP** | Many short transactions, point reads/writes, concurrency, strict integrity | Normalised (3NF-ish), keys and constraints, narrow indexes, short transactions, row-level locking/MVCC |
| **OLAP / analytics** | Large scans, aggregations, history, few concurrent heavy queries | Star/snowflake schema, columnar storage/columnstore, partitioning by date, pre-aggregation, denormalised dimensions, batch loads |
| **Operational reporting** | Reports against live data | Reporting views, read replicas or replicas/snapshots, indexed views/materialized views; avoid locking OLTP |
| **HTAP / mixed** | Both on one system | Possible with columnstore/hybrid features; check resource isolation |
| **Time series / events** | Append-heavy, time-ordered, retention | Partition by time, minimal indexes, compression, rollups, retention automation |
| **Document-oriented** | Self-contained aggregates | JSON columns or document store; index queried paths |
| **Geospatial** | Location queries | Spatial types and indexes (SQL Server spatial, PostGIS, MySQL spatial, Oracle Spatial) |
| **Search-oriented** | Text relevance | Database full-text or a dedicated search engine |
| **High-volume ingestion** | Sustained inserts | Batching, bulk APIs, minimal indexes, partitioning, queueing, backpressure |

Do not design an operational database as a data warehouse or the reverse without evaluating the
actual workload. Separate analytical load from OLTP when it harms transactional performance.

## Deployment architecture
- **Single database (default):** simplest to operate and keep consistent. Use schemas to separate domains logically.
- **Multiple databases:** separate lifecycle, security or scaling needs; cross-database transactions and joins become harder (linked servers, foreign data wrappers, distributed transactions).
- **Database per service (microservices):** autonomy and isolation; costs: no cross-service joins/transactions, need events/sagas, duplicated reference data, harder reporting. Use only when services genuinely own distinct data and teams.
- **Shared database across applications:** coupling risk; control with schemas, views and permissions; prefer APIs where feasible.
- **Cloud-managed databases (Azure SQL, RDS/Aurora, Cloud SQL, managed PostgreSQL/MySQL):** offload patching/backups/HA; check feature limits, versions, extension support, cost, and exit strategy. A DBA still needs to own schema, indexing, and performance.
- **Hybrid / on-premises plus cloud:** consider latency, data residency, replication and security perimeters.
- **Embedded (SQLite):** local apps, tests, edge devices; single-writer constraints.

## Multi-tenancy
| Model | Isolation | Cost/complexity | Notes |
|---|---|---|---|
| Database per tenant | Strongest | Highest ops cost, many databases | Good for large/regulated tenants; per-tenant backup/restore |
| Schema per tenant | Strong | Medium; migrations multiply | Watch catalogue bloat |
| Shared tables with `tenant_id` | Logical only | Lowest | Enforce via row-level security, mandatory tenant filter in every query, composite keys/indexes starting with tenant, tests for leakage; noisy-neighbour risk |
Choose by isolation/compliance needs, tenant count and size distribution, and operational capacity. Hybrid (shared for small, dedicated for large) is common.

## Scalability techniques (use in this order, only as needed)
1. **Fix the queries and indexes first.** Most "scaling problems" are missing indexes, N+1 queries, or excessive data transfer.
2. **Right-size** hardware/service tier; tune configuration, memory, storage IOPS.
3. **Connection pooling** and sensible pool sizes; reduce chatty access.
4. **Caching** (application, Redis): define invalidation; never cache what you cannot afford to be stale.
5. **Read replicas:** offload reads/reporting; replication lag means stale reads; route carefully (read-your-writes).
6. **Materialized views / summary tables:** precompute expensive aggregates; define refresh.
7. **Partitioning (single instance):** table/index partitioning by range/list/hash helps maintenance (drop old partitions), pruning and large-table management; it does not automatically speed up queries, and keys/indexes must align with the partition key.
8. **Archiving and retention:** keep hot data small.
9. **Vertical partitioning / splitting wide or rarely used columns** into companion tables.
10. **Sharding (horizontal across instances):** last resort; requires a shard key, cross-shard query/transaction handling, rebalancing, and operational tooling. Evaluate managed distributed SQL systems before hand-rolled sharding.
11. **Distributed transactions** (2PC/MSDTC/XA) are fragile and slow; prefer designs avoiding them (sagas, outbox pattern, idempotent consumers).

## Consistency and availability
- **ACID** for transactional integrity; **eventual consistency** is acceptable only where the business tolerates stale or reordered data and conflicts are handled.
- CAP/PACELC: under network partition choose consistency or availability; otherwise latency vs consistency. Document the choice per data set.
- **High availability:** synchronous vs asynchronous replication (RPO impact), automatic failover, quorum, clustering (Always On Availability Groups/Failover Clusters, PostgreSQL streaming replication with Patroni or managed HA, MySQL Group Replication/InnoDB Cluster, Oracle Data Guard/RAC). HA is not backup.
- **Multi-region:** latency, conflict resolution, data residency, failover testing, cost. Single-writer with regional read replicas is simpler than multi-writer.
- Define RPO/RTO with the business first; architecture follows.

## Decision output
When recommending an architecture state: requirement(s) driving it, chosen option, simpler alternative considered and why insufficient, operational cost (monitoring, backup, skills), consistency implications, and an incremental path (start simple, evolve when metrics demand).
