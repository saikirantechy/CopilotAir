# Database Diagnostics (Read-Only Audit)

## Summary

- PostgreSQL Windows service observed: `postgresql-x64-18` (Running, Automatic)
- Port 5433 is listening (TCP listen observed on `0.0.0.0:5433` / `::5433`)
- `psql` binary exists: `C:\Program Files\PostgreSQL\18\bin\psql.exe`
- Direct DB listing/query via `psql -U postgres -p 5433 -w` failed with: `fe_sendauth: no password supplied`

## What this means

- PostgreSQL is installed and running.
- This audit could **not** inspect database names, schemas, tables, or Prisma migration state because credentials were not available and no password was supplied.
- The previously reported Prisma `P3005` error (schema not empty) was not reproduced in this audit session.

## Safety / scope decision

The Meera Mantle quickstart project in this workspace does not require PostgreSQL for the text agent flow (`rasa train` / `rasa inspect` with REST/Inspector channels).  
No database changes were made. No Prisma reset/migration commands were run.

## Recommended next diagnostic (requires credentials / approval as needed)

Run only read-only queries after providing credentials securely (do not paste secrets into logs):

```powershell
& "C:\Program Files\PostgreSQL\18\bin\psql.exe" -U postgres -p 5433 -d postgres -c "SELECT version();"
& "C:\Program Files\PostgreSQL\18\bin\psql.exe" -U postgres -p 5433 -d postgres -c "SELECT datname FROM pg_database ORDER BY datname;"
```

Do **not** run destructive commands (`dropdb`, schema drops, `prisma migrate reset`).
