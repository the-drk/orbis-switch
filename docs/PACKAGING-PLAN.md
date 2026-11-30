# Package requirements review

This is a plan, not an installable-package or console-test result.

## Validated minimal staging check

Run 46521132315 (f98b8a8) passed SFO read-back, explicit staging allowlist,
GP4 path-list and EBOOT-copy hash checks. Runtime job: 40s with cache reuse;
host tests: 10s. This is internal staging validation, not PkgTool acceptance.

`scripts/stage-package.py` generates a minimal stage with only EBOOT, generated
SFO metadata and an original 512x512 geometric icon, plus a GP4 descriptor. It
reads SFO values back and checks the explicit GP4 file list and EBOOT copy hash.
`ORSW00001` / `IV0000-ORSW00001_00-ORBISSWITCH000000` are provisional development
identifiers, distinct from upstream EDPS00001, not globally reserved or verified
against the user's installed titles. The GP4 has not been accepted by PkgTool.
No module, homebrew binary, key, firmware or game is included. The inherited
`/data/edenps4` path was inherited; the frontend now selects `/data/orbis-switch`
(fresh-build validation pending). No automatic migration touches existing data.
Hosted-only candidate PKG creation is now enabled for validation; publication and
console installation are not. The title ID still requires an installed-app check.

## Current inputs

- Hosted builds generate ELF, converted OELF and fake-signed EBOOT. Cache reuse
  preserves the original build hashes/commit; static inspection runs afresh.
- The frontend links PS4 system libraries. Do not bundle Sony system modules or
  copy modules from a console into GitHub/CI. The SDK packaging helper's generic
  optional module-copy behavior is not approval to ship such files.
- `frontend/main.cpp` optionally tries `/app0/assets/misc/hbmenu.nro`. That binary
  was deliberately omitted from this fork. A package without it must not claim
  to include a homebrew test: choose a separately built, licensed public-source
  diagnostic later and record its provenance before inclusion.
- Keys, firmware, games, updates and user configuration belong on the user's
  console, not in the package or Actions cache. Existing `/data/edenps4` paths
  are inherited and need migration/collision review before release.

## Before producing a candidate PKG

1. Review converted OELF dynamic metadata and encoded imports; basic SELF file
   signatures/bounds alone do not establish symbol availability on the console.
2. Choose a distinct project title ID/content ID after checking existing apps;
   do not silently reuse upstream `EDPS00001` and overwrite its installation.
3. Generate `sce_sys/param.sfo` with project title, version and selected IDs, and
   an original/generated icon with documented provenance.
4. Use a reviewed explicit staging allowlist: generated EBOOT, generated metadata
   and only individually approved public-source runtime assets. No recursive
   copying of SDK modules, source trees or private user directories.
5. Audit the pinned SDK packaging script and host-tool requirements before use.
   Do not silently fetch unpinned legacy OpenSSL packages for the host packager.
6. Validate GP4 paths, SFO values and resulting package file list/hashes. Keep
   package creation separate from publishing or console execution approval.

The inherited `docs/INSTALL.md` describes upstream results and upstream packaging,
not a validated installation procedure for this fork.
