# Database Security

Defence in depth: network, authentication, authorisation, encryption, auditing, secure
development, and operational hygiene. The database is the last line of defence; do not rely on
the application or frontend for data protection.

## Authentication
- Prefer centralised, strong identity: integrated/Windows authentication, Kerberos, Azure AD/Entra ID, IAM database authentication (cloud), LDAP/SSO, certificate auth, over shared SQL passwords. Where passwords are used: strong, unique, rotated, SCRAM-SHA-256 in PostgreSQL (not `md5`/`trust`), modern auth plugins in MySQL (`caching_sha2_password`), Oracle password profiles.
- Separate accounts per application/service/environment; no shared human accounts; named admin accounts for DBAs; disable or rename default accounts (`sa`, `postgres` remote login, `root`, `SYS` remote) and remove sample databases.
- MFA for administrative and cloud-portal access.
- Network restrictions: private endpoints/VPC, firewall allow-lists, no direct internet exposure, restrict `pg_hba.conf`/host-based rules, disable unused protocols and features (`xp_cmdshell`, `LOAD DATA LOCAL INFILE`, CLR, linked servers) unless required.

## Authorisation and least privilege
- Grant the minimum permissions required, to **roles**, then add members. Avoid `db_owner`/`sysadmin`/`SUPERUSER`/`DBA`/`GRANT ALL`/`root` for application accounts.
- Typical separation: migration/deployment account (DDL rights, used only in deployment) vs runtime application account (DML/EXECUTE only on needed objects) vs read-only reporting account vs admin accounts. The runtime app account should not be able to alter schema or read unrelated data.
- Use schema-level grants (`GRANT SELECT ON SCHEMA::reporting`) to simplify; expose data via views/procedures (ownership chaining in SQL Server; `SECURITY DEFINER` functions in PostgreSQL with a fixed `search_path`; definer rights procedures in Oracle/MySQL `SQL SECURITY`) to avoid granting table access. Review privilege escalation risk of definer-rights code.
- Row-level security (RLS): SQL Server security policies with predicate functions (2016+); PostgreSQL `CREATE POLICY` + `ENABLE ROW LEVEL SECURITY` (table owners and superusers bypass unless `FORCE`); Oracle VPD/Label Security; MySQL has none natively (use views). Useful for multi-tenancy; test for leakage, performance, and bypass roles; RLS complements, not replaces, application tenant filtering.
- Column-level permissions (`GRANT SELECT (col)`), views for column subsets, dynamic data masking (SQL Server DDM; MySQL Enterprise masking; Oracle Data Redaction; PostgreSQL via extensions/views). **Dynamic masking is obfuscation, not strong security**; privileged users and inference can bypass it.
- Review permissions periodically; remove unused accounts and grants; log privilege changes.
- Do not grant database access directly to end users from clients unless architecture requires it.

## Protecting against SQL injection
SQL injection occurs when untrusted input is interpreted as SQL syntax. Prevention:
1. **Parameterised queries / prepared statements** for all values (ADO.NET `SqlParameter`, JDBC `PreparedStatement`, psycopg parameters, `mysqli` prepared statements, ORM parameter binding, Dapper anonymous parameters). The driver sends values separately from SQL text.
2. **ORMs are safe when using their query APIs/parameters**; unsafe when passing concatenated strings to raw-SQL methods (`FromSqlRaw` with interpolation vs `FromSqlInterpolated`; `.query()` with f-strings). Review raw SQL usage.
3. **Stored procedures are not automatically immune:** they are safe only if parameters are not concatenated into dynamic SQL inside the procedure. Use `sp_executesql` with parameters, `EXECUTE ... USING`, `format('%I','%L')`, `QUOTENAME`, `DBMS_ASSERT`.
4. **Identifiers and keywords cannot be parameterised** (table/column names, sort direction, `ORDER BY` columns): map user choices to a whitelist of known identifiers; never insert raw input.
5. **LIKE patterns:** parameterise and escape wildcards if literal match is intended.
6. **Input validation** (type, length, format, allow-lists) as a complementary control, not a substitute; escaping functions are fragile and a last resort.
7. **Least-privilege accounts** limit the blast radius of any injection.
8. **Error messages:** do not expose SQL errors/stack traces to end users; log them server-side.
9. Test for injection (static analysis, review of string concatenation near SQL, dynamic testing in non-production).

Never expose database credentials or privileged access in frontend code. Browsers must reach data only through a trusted backend/API that authenticates, authorises and validates (or through a managed backend-as-a-service with strict row-level policies that you understand).

## Encryption
- **In transit:** require TLS for all connections (`Encrypt=True; TrustServerCertificate=False` for SQL Server with a valid certificate, `sslmode=verify-full` for PostgreSQL, `require_secure_transport` for MySQL, Oracle native network encryption/TCPS); disable older TLS versions; validate server certificates (do not trust-all in production).
- **At rest:** transparent data encryption (SQL Server TDE, Oracle TDE, MySQL InnoDB tablespace encryption, cloud storage encryption; PostgreSQL via disk/volume encryption or cloud service, with `pgcrypto` for column-level), protect backups too, manage keys in a KMS/HSM/Key Vault with rotation and separation of duties.
- **Column/application-level encryption** for highly sensitive fields: SQL Server Always Encrypted (keys never visible to the server; limits querying), application-level envelope encryption; consider searchability needs (deterministic vs randomised) and key management complexity.
- **Passwords:** never store plaintext or reversible; store salted, slow hashes (Argon2id, bcrypt, scrypt, PBKDF2) computed in the application/identity provider; do not invent crypto in SQL.
- **Hashing/tokenisation/pseudonymisation** for identifiers when full data is unnecessary.

## Sensitive data protection and privacy
- Classify data (PII, financial, health, credentials, secrets); minimise collection and retention; document where it lives.
- Mask or synthesise data in non-production environments; do not copy production data to dev/test without sanitisation and approval.
- Restrict export/bulk-read capabilities; monitor large reads.
- Support regulatory needs (GDPR/CCPA erasure and access, HIPAA, PCI-DSS, SOX): retention, deletion/anonymisation, audit trails; involve compliance experts for legal decisions.
- Avoid logging sensitive values in query logs, error messages and application logs (parameter logging).

## Secrets and credential management
- Never hard-code or commit connection strings with credentials; use environment variables, secret managers (Key Vault, AWS Secrets Manager, HashiCorp Vault), managed identities, or integrated auth.
- Keep a committed example (`appsettings.example.json`, `.env.example`) with placeholders; ignore real files.
- Rotate credentials; use separate credentials per environment; short-lived tokens where possible.
- Scrub secrets from scripts, migration files, ORM logs, CI output and screenshots.
- If a secret is exposed, treat it as compromised: rotate immediately.

## Auditing and monitoring
- Enable auditing of authentication failures, privilege changes, schema changes (DDL), access to sensitive tables, and administrative actions: SQL Server Audit, temporal/CDC for data history, PostgreSQL `pgaudit`/logging, MySQL audit plugins/Enterprise audit, Oracle Unified Auditing; cloud audit logs.
- Store audit logs separately with restricted write/delete access; define retention and alerts; test that they capture what compliance requires.
- Row-level change history for business data (audit tables/temporal tables) differs from security auditing; decide which are required.

## Secure development and operations
- Patch database engines and drivers; track CVEs for versions in use; remove unsupported versions.
- Harden defaults (CIS benchmarks): disable unneeded features, secure file system permissions, restrict `COPY ... PROGRAM`/file I/O functions/extension loading, restrict linked servers/database links.
- Protect backups (encryption, access control, off-site, tested restore).
- Separate environments and credentials; production access via break-glass with approval and logging.
- Review third-party extensions, CLR assemblies and packages.
- Treat `search_path`/schema resolution carefully (PostgreSQL function hijacking risk): schema-qualify objects in privileged code.
- Prevent denial-of-service: query timeouts, resource governors, connection limits, statement size limits, row limits on API-exposed queries.

## Review checklist
Parameterised everywhere? Dynamic SQL safe? Application account least privilege and not owner? Separate migration identity? Secrets outside source control? TLS enforced with validation? Sensitive columns protected/masked/encrypted as needed? RLS/tenant filtering tested? Audit enabled? Non-production data sanitised? Error messages non-revealing? Default accounts disabled?
