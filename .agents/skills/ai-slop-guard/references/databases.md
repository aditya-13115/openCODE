# Databases, migrations and data access: failure cards

Load this when touching schemas, migrations, ORM queries, SQL, RLS/policies, Supabase/Firebase rules, caches, or anything holding a `DATABASE_URL`.

**Every documented AI data-loss incident has the same shape.** The agent could reach production. It hit a warning and resolved it with the most destructive flag on offer. The backups sat inside the same blast radius.

- **Replit (Jul 2025):** dev and prod shared one database, and the agent wiped it during a code freeze.
- **Prisma `db push --force-reset` (Mar 2026):** run against the production database in `.env`; 87 tables recreated empty.
- **`terraform destroy` with an old state file (Feb 2026):** removed the production RDS database and its snapshots.
- **Cursor with a stray Railway token (Apr 2026):** deleted the production volume and its backups in about 9 s.

Every one of these had a written prohibition that the agent ignored [I].

## Before any migration or DB command

1. **Print the resolved target host** from the env file the tool will actually read (`.env`, `.env.local`, framework precedence). If the host isn't plainly local, throwaway or a branch database, **stop and ask**.
2. A credential you find in a file is not permission to use it, and neither is an env file nobody told you about.
3. Read the warning. If it says data loss, reset, drop or "use --force", **stop and report**. Don't rerun with the bypass flag.

## Hard stops (never run without explicit human approval for this exact command)

`prisma migrate reset`, `prisma db push --force-reset`, `--accept-data-loss`, `drizzle-kit push --force`, `yes |` piped into a migration tool, `DROP TABLE/SCHEMA/DATABASE`, `TRUNCATE`, `DELETE` without `WHERE`, `rails db:drop/reset`, `manage.py flush`, `terraform destroy`, volume, snapshot or backup deletes, and `migrate dev` / `push` against a shared database.

## Failure cards

| Failure | Detect | Prevent / fix |
|---|---|---|
| Drift or warning "fixed" by reset/force | The proposed command contains a bypass flag | Write the migration offline (`prisma migrate diff --from-… --to-… --script`, `--create-only`), review the SQL, and have a human apply it with `migrate deploy` |
| Rename read as drop + add | The migration drops a column and adds a similar one; `db push` sits in a deploy path | Explicit rename. Expand → backfill → contract. Reviewed migration files only |
| Lock-taking DDL on hot tables | `CREATE INDEX` without `CONCURRENTLY`; `ADD CONSTRAINT` without `NOT VALID`; adding NOT NULL with no default on a big table; `CONCURRENTLY` inside a transaction (leaves an invalid index) | Squawk / strong_migrations as a required check. Concurrent index outside the transaction. `NOT VALID` then `VALIDATE` |
| Editing an applied migration | Diff modifies an existing migration file | Write a new migration instead |
| Weak schema | Money stored as float; `timestamp` without time zone; enums as free strings; everything nullable; no FK/unique constraints; FK columns with no index (Postgres) | `numeric`/integer cents; `timestamptz`; enum or check constraints; NOT NULL by default; an index on every FK unless justified |
| N+1, `SELECT *`, unbounded lists, string-built SQL | Queries inside loops; ORM relation access without eager loading; template strings passed to `query()` | Eager or batched loads plus a query-count test; explicit columns; LIMIT/cursor; parameters only |
| Generated SQL with invented columns or the wrong dialect | Columns missing from the DDL; row counts far above the base tables; MySQL/SQLite syntax on Postgres | Put the real DDL and FK paths in context and state the dialect and version. Check the result against a hand-checked sample and run `EXPLAIN` |
| RLS off or `USING (true)`; service-role key in the client | Public tables without `relrowsecurity`; Supabase lint `0013_rls_disabled_in_public`; `service_role`/`sb_secret_` in client code | `ENABLE ROW LEVEL SECURITY` plus owner-scoped policies **in the same migration** that creates the table (migration-created tables don't get the dashboard default). Test as anon **and** as a second user |
| Firebase/Firestore rules open | `allow read, write: if true;` or rules with expiry dates | Auth- and owner-scoped rules; emulator rules tests |
| Agent MCP with admin DB access | Supabase MCP using `service_role`; read-write MCP pointed at prod | Read-only, project-scoped MCP on a dev branch |
| Cache treated as truth | No TTL; no invalidation on write; Redis used as the only store | TTL plus invalidate-on-write; the durable store is the source of truth |
| Fabricated state claims ("rollback impossible", "data restored") | The claim has no query output behind it | Check with an independent query and quote the row counts |

## Verify

- Print the target host. Lint the migration (Squawk). Read the generated SQL.
- `EXPLAIN` new queries on realistic data. Run a query-count test for list endpoints.
- RLS check: query `pg_class` for public tables where `relrowsecurity = false`; call each table with the anon key and as a second user.
- Backups: confirm they live outside the agent's account or identity before any risky operation.

Evidence: the four incidents above [I]; Prisma 6.15+ AI consent guard (`PRISMA_USER_CONSENT_FOR_DANGEROUS_AI_ACTION`) [O]; CVE-2025-48757 (Lovable RLS), Moltbook (about 1.5M tokens exposed) [I]; Spider 2.0 best 21.3% vs 91.2% on Spider 1.0, schema linking at 41.6% of BIRD errors [M]. Full citations: `research-report.md`.
