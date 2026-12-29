---
classification: null
created: '2026-12-27T16:45:50.912+01:00'
id: acf6bf2c-3863-4884-b951-fc65b509c10d
status: draft
type: sop
updated: '2026-12-29T10:45:10.850+01:00'
version: 1.1.0
---

# Adopting the CI Gate Standard

## Purpose

This SOP describes how a repository adopts the CI gate standard: a new
repository generates from the biz.dfch.CiGateCi template, and an existing
repository migrates to the skeleton. The outcome is a repository whose CI runs
the mandatory gate set, each gate as one `just` recipe, with every tool pinned
and the marker adopted.

## Scope

This SOP covers the adoption steps for a new repository and for an existing one.
It does not restate the standard itself (see the CI Gate Standard SOP) or the
internals of the language packs.

## Definitions

- Skeleton: the self-gating repository that biz.dfch.CiGateCi provides.
- Marker: the vendored manifest plus `tools/standard.env` that detects drift.
- Pack: a language pack under `packs/` (python, dotnet, java, js-ts, sql, lua, cpp).

## Roles and Responsibilities

### Accountable

The owner of the adopting repository.

### Responsible

- The maintainer of the adopting repository, or the coding agent acting for it.

### Support

- biz.dfch.CiGateCi: the skeleton, the gate scripts, the packs and the version table.

### Consulted

- None.

### Informed

- None.

## Safety and Precautions

- Run every gate locally (`just <gate>`) until green before opening a pull request.
- Keep the commits of a migration conventional; the `commit-check` gate rejects the rest.
- Record any accepted deviation from the marker in `tools/standard-deviations.txt` rather than editing a copied gate file silently.

## Procedure

### Step 1: new repository - generate from the template

Create the repository from the biz.dfch.CiGateCi template (the template-repo feature). The generated repository carries the skeleton: the justfile, the gate scripts, the marker files and the CI workflow.

### Step 2: set the language

Add the packs the repository needs (`packs/python`, `packs/dotnet`, `packs/java`, `packs/js-ts`, `packs/sql`), wire their gates into the justfile, and set the interpreter and toolchain versions in `tools/versions.env`.

### Step 3: align the versions

Set `tools/versions.env` to the recommended set in the version-table TXT - the full
v1.2.0 set: the 26 keys that `check-pins` requires (the nine of the v1.1.0 set plus the
17 v1.2.0 pins of feat-6, decisions D23-D26) - and run `just check-pins` until it passes.

### Step 4: existing repository - migrate

Copy the skeleton (justfile, `tools/gates/`, the marker files, the CI workflow and the setup action) into the repository, adapt the paths and the language, and remove the old gate mechanisms.

### Step 5: install the hooks

Run `pre-commit install` so the commit-msg hook (Conventional Commits) is active. The hooks call the just recipes only.

### Step 6: adopt the marker

Vendor the manifest of the standard version adopted, pin it in `tools/standard.env`, and run `just check-standard` until it passes.

### Step 7: make the gates required checks

Add the gate jobs as required checks in the branch-protection ruleset (an owner step on the forge).

### Step 8: verify

Run every gate locally until green, then open a pull request; the CI run is the verification (task 120.140 of feat-1 is exactly this step).

## Related Artifacts

### Sops

- SOP 5a8470d9-563e-4663-952b-1e3a53f66cf0: CI Gate Standard

## More Information

The skeleton, the gate scripts and the packs live in biz.dfch.CiGateCi. The recommended tool versions are in the version-table TXT that accompanies the CI Gate Standard SOP.

## Updates

### 2026-12-29 09:44:31.185+00:00 - The v1.2.0 version set

Step 3 names the full v1.2.0 set: the version-table TXT and `tools/versions.env` carry
the 26 keys that `check-pins` requires (the nine of the v1.1.0 set plus the 17 v1.2.0
pins of feat-6, decisions D23-D26); the feat-6 review fix round (finding E1) aligned the
TXT with the file, so an adopter who follows this SOP passes `check-pins`.

### 2026-12-27 15:45:50.752+00:00 - Created

The adoption checklist SOP: how a new repository generates from the template and how an existing repository migrates to the self-gating skeleton.
