# Lua gate pack (reference)

Reference gates for a Lua repository. Part of the CI gate standard
(biz.dfch.CiGateCi). No current repo uses Lua, so this pack names the tools and
the shape; the pins land when a Lua repo first needs them.

## Tools and pins

| Tool | Role | Pin |
|---|---|---|
| stylua | format (`--check`) | TBD (the first Lua repo) |
| luacheck | lint | TBD |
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

## Adoption

When a Lua repo needs the standard: pin the three tools, copy the recipes, add a
CI job per recipe, and record the pins in `tools/versions.env`.

## Reference

Decision D5 (the deferred languages); BydCanProtocol is the C++ analogue.
