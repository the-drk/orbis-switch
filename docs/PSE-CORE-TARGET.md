# Second build target: ps4-switch-emu core

**Status: builds on hosted CI (run 46529446460); nothing else validated.** Compiles and links to an `eden-cli` ELF.
No EBOOT/package, import comparison, console run or performance result exists for this target.

## Why a second target

The main build (`bootstrap.yml`) is based on nx-on-orbis: Eden `5f142c79` plus 27 patches. Its upstream result was
Mario Kart 8 Deluxe at 13-16 fps with wrong colors, no PS4 Pro GPU mode and no accepted fastmem. The
ps4-switch-emu core (pinned in `docs/SOURCES.json`) was read to contain, per its own README and sources:

- fastmem and multi-core dynarmic
- a PS4 Pro GPU experiment (`patches/mesa-ps4-pro*.patch`, levels 0-2 chosen by `gpu-pro.txt`, level 0 = base-PS4 behaviour)
- DualShock 4 rumble/motion, saves, DLC install and a launcher

These are upstream claims. This project has not built or run any of it. `pse-core.yml` exists to answer one
question cheaply: **does that core build on hosted CI**, so the two bases can be compared on the same footing.

## What the workflow does

`pse-core.yml` (manual dispatch) clones ps4-switch-emu at the revision in `docs/SOURCES.json`, initialises its two
submodules, then runs that project's own container build: `setup-toolchain.sh`, `build-mesa.sh`, `build-eden.sh`.
It uploads text manifests only (source revisions; hash and `file` output of any `eden*` executables found).
It does not package, cache, run games or use private assets.

## Known differences from the main target (do not assume they share anything)

| | main target | this target |
|---|---|---|
| Toolchain | OpenOrbis + `orbis-sdk-v1`, LLVM 18 | OpenOrbis + PacBrew in a container, clang 21 |
| GPU driver | prebuilt Mesa RADV from `orbis-sdk-v1` | Mesa built from source with DolphinPS4 patches |
| Runtime | `orbis-compat` | DolphinPS4 runtime |
| Output | ELF, OELF, EBOOT checked | ELF 76.8 MB (11 PS4 libs: main's 9 plus libSceLibcInternal and libSceRandom); OELF 78.6 MB and EBOOT 60.4 MB converted, segment check passed; no package |

## Unverified assumptions in the workflow

- ~~Disk and time limit~~: the first passing run fit on a hosted runner and completed inside the limit.
- ~~Executable name~~: confirmed, `bin/eden-cli`.
- ~~Upstream scripts unchanged~~: they did not. DolphinPS4 has no executable files, so the workflow runs `chmod +x` on its
  scripts, toolchain wrappers and the ps4-switch-emu scripts (see BUILD-RESULTS).
- The upstream `eden/` submodule fetch works with `--depth 1` at the pinned commit.

## Gates before this target is trusted

1. Done once (run 46529446460). Keep recording every run in `BUILD-RESULTS.md`.
2. Done for the intermediate ELF and for the OELF/EBOOT conversion (see BUILD-RESULTS). Next: SCE-aware import
   decoding of the converted OELF (`scripts/inspect-orbis-imports.py ELF OELF`, pending its first run), then a
   side-by-side comparison with the main target's OELF. Do not assume the same SDK imports.
3. Package build and console test: see `docs/PSE-CORE-CONSOLE-TEST.md`. Only then consider console tests, under the project rule that console runs need separate approval.
4. Keep Pro GPU mode and fastmem at upstream defaults. Enabling either needs its own validated step.

## Handoff notes for the next session (human or AI)

- This file and the workflow came from a Claude session that could not push or launch Actions (no valid GitHub
  token). They were prepared as a patch for the owner to apply.
- Source facts used: ps4-switch-emu README and `docker/run.sh`, `scripts/build-eden.sh`, `scripts/build-mesa.sh`
  at the pinned revision. Eden4 comparison notes are in the separate `ps4-switch-fusion` workspace, not in this repo.
- Eden4's `tools/jit-harness` assumes Eden4's own layout (`eden/ps4/configure.sh`, `eden/.cache/cpm/...`) and its
  JIT changes under `DYNARMIC_PAGE_REUSE_TEST`; it will not run against either core without adaptation.
