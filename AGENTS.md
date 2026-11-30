# Project instructions

## Keep progress understandable

- After each successfully validated change, update README.md's status and
  progress log with a plain-language description, the benefit or purpose, and
  a commit/test/run link where available. Group related changes to keep it short.
- Put implemented but unverified changes in the pending section, not under
  verified successes. Move them only when the relevant validation passes.
- Record failed hosted runs and their causes in docs/BUILD-RESULTS.md. Do not
  equate a passing host test, runtime build or package build with console success.
- Keep historical upstream results separate from this project's results.
- Explain necessary technical terms; avoid inflated performance claims.

## Scope and safety

- Preserve source provenance, licenses and upstream credits.
- Keep private assets, keys, firmware, captures and raw runtime logs out of Git
  and CI. Ask before local builds, probes or console runs.
- Track every Actions run launched through completion and report the result.
- Preserve and respect instructions within imported components. Do not remove
  policy files to bypass restrictions or submit prohibited upstream contributions.
