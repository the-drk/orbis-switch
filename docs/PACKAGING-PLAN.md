# Package requirements review

This is a plan, not an installable-package or console-test result.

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
