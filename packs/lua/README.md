# Lua gate pack (reference)

Reference gates for a Lua repository. Part of the CI gate standard
(biz.dfch.CiGateCi). No current repo uses Lua, so this pack names the tools and
the shape; the pins land when a Lua repo first needs them.

## Tools and pins

| Tool | Role | Pin |
|---|---|---|
| stylua | format (`--check`) | TBD (the first Lua repo) |
| luacheck | lint + dead code | `LUACHECK_VERSION` + `LUACHECK_SHA256` (checksummed download, Linux x86_64; the dead-code gate) |
| busted | test | TBD |

## Gates (shape)

```just
# Gate: the Lua passes luacheck.
lint-lua:
    @luacheck .

# Gate: the Lua is formatted (stylua --check).
format-lua:
    @stylua --check .

# Test: the Lua tests pass (busted).
test-lua:
    @busted
```

## Dead code: the dead-code gate (feat-6, phase 130)

The standard `dead-code` recipe (tools/gates/dead_code.py) is the dead-code gate of
the lua pack: it detects a `*.lua` file or a `.luacheckrc` at the root and runs
luacheck (pinned as `LUACHECK_VERSION` of tools/versions.env - the pinning rule: a
checksummed download; the OSV-Scanner pattern of phase 120: `LUACHECK_SHA256` is the
sha256 of the release binary; the gate downloads the Linux x86_64 binary, verifies the
checksum and caches it in `build/tools/luacheck-<version>/`; the gate runs on Linux
x86_64 only, like OSV-Scanner). The gate is blocking by default: exit 1 on any
finding (a Lua warning), no WARN mode; a Lua syntax error is an operational error
(exit 2).

The gate runs luacheck at the root, so the `.luacheckrc` of the root applies (the
luacheck config convention: the config is discovered from the working directory).

A finding is removed only through explicit configuration: the `.luacheckrc` config -
the `ignore` codes (W211 is the code of the unused variable and of the unused
function), `std`, `exclude_files` and the inline `-- luacheck:` annotations.

```just
# Gate: the dead code of the repository, per language pack (lua: luacheck).
dead-code:
    @uv run --frozen python tools/gates/dead_code.py
```

One CI job (job id `dead-code`).

## Adoption

When a Lua repo needs the standard: pin the three tools, copy the recipes, add a
CI job per recipe, and record the pins in `tools/versions.env`.

## Reference

Decision D5 (the deferred languages); BydCanProtocol is the C++ analogue.
