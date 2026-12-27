# Python gate pack

Gates for a repository whose code is Python. Part of the CI gate standard
(biz.dfch.CiGateCi); the standard's core gates (tools/gates/) are language
agnostic and stay, this pack adds the Python-specific ones.

## Tools and pins

| Tool | Pin | Source |
|---|---|---|
| Python | 3.14.11 | `.python-version`, `PYTHON_VERSION` |
| uv | 0.13.17 | `UV_VERSION` |
| ruff | >=0.17.8,<0.18 | the repo `pyproject.toml` dev group, locked by `uv.lock` |
| pytest | >=9.2.0,<10 | the repo `pyproject.toml` dev group, locked by `uv.lock` |

The tools run through `uv run --frozen`, so the lock file pins them; the
versions above are the reference set (decision D4).

## Gates

```just
# Lint: format and check with ruff.
lint-python:
    @uv run --frozen ruff format --check .
    @uv run --frozen ruff check .

# Test: the suite.
test:
    @uv run --frozen pytest
```

CiGateCi's own `justfile` is the reference implementation (its `lint-python`
and `test-gates` recipes).

## Adoption

1. Add ruff and pytest to the `dev` dependency group; run `uv lock`.
2. Copy the recipes above into the justfile; add a CI job per recipe.
3. Set `pyproject.toml` `[tool.ruff]` (line-length, target-version, include,
   exclude) and `[tool.pytest.ini_options]` (testpaths).

## Reference

biz.dfch.CiGateCi (this repo) and GraphMgr feat-25 (the Python CI tooling).
