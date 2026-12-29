# SQL gate pack

Gates for a repository that carries SQL (migrations, queries, schemas). Part of
the CI gate standard (biz.dfch.CiGateCi); the core gates stay, this pack adds
the SQL ones.

## Tools and pins

| Tool | Role | Pin |
|---|---|---|
| sqlfluff | lint the SQL (it parses as it lints) | feat-62 sqltools requirements |
| sqlglot | parse / transpile (a syntax gate) | feat-62 sqltools requirements |
| squawk | Postgres-specific lint (migrations) | feat-62 sqltools requirements |
| pglast | the real Postgres parser (a syntax gate) | feat-62 sqltools requirements |

The four static tools are pinned for Python 3.14 in the feat-62 pg-sandbox
toolset (its `bin/160-160-01-sqltools-requirements.txt`); an adopting repo
copies that pin into its own lock or requirements file.

## Gates

```just
# Gate: the SQL passes sqlfluff.
lint-sql:
    @uv run --frozen sqlfluff lint .

# Gate: the Postgres migrations pass squawk (adjust the path and the rules).
lint-migrations:
    @uv run --frozen squawk $(git ls-files 'migrations/*.sql')
```

A parse or transpile gate (sqlglot, or pglast for the real Postgres dialect) is
a small script the adopting repo adds when it needs one.

## Dead code: deferred (feat-6, phase 130)

The standard dead-code gate (tools/gates/dead_code.py, the recipe `dead-code`)
detects a `*.sql` file at the root and reports "SQL: deferred - no viable tooling"
as an informational line; it NEVER fails on SQL. No viable dead-code tooling exists
for SQL (the plan, REQ-003); when one emerges, it joins this pack.

## Adoption

1. Pin the four tools (the feat-62 requirements) in the repo's uv/requirements.
2. Copy the recipes into the justfile; add a CI job per recipe; the tools run
   through `uv run --frozen`, so the lock pins them.

## Reference

feat-62-sys0-postgres-sandbox (the pg-sandbox static SQL tools).
