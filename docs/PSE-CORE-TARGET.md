# Second build target: ps4-switch-emu core

**Status: hosted build, conversion, static import comparison and package creation passed.**
Run [46591642986](https://github.com/the-drk/orbis-switch/actions/runs/46591642986) records 241 matching
imports and a 62,259,200-byte PKG. Independent contents passed run 46601941661.
The owner reports installation and settings startup on PS4 Pro firmware 13.52,
but homebrew returns to the emulator menu. Performance and stable guest execution
remain unvalidated; this is not general firmware compatibility certification.

## Why a second target

The main build (`bootstrap.yml`) is based on nx-on-orbis: Eden `5f142c79` plus 27 patches. Its upstream result was
Mario Kart 8 Deluxe at 13-16 fps with wrong colors, no PS4 Pro GPU mode and no accepted fastmem. The
ps4-switch-emu core (pinned in `docs/SOURCES.json`) was read to contain, per its own README and sources:

- fastmem and multi-core dynarmic
- a PS4 Pro GPU experiment (`patches/mesa-ps4-pro*.patch`, levels 0-2 chosen by `gpu-pro.txt`, level 0 = base-PS4 behaviour)
- DualShock 4 rumble/motion, saves, DLC install and a launcher

These feature/runtime claims remain upstream claims, beyond the limited owner-reported launcher test.
`pse-core.yml` provides a separate hosted build/conversion/package baseline; it is not a runtime comparison.

## What the workflow does

`pse-core.yml` (manual dispatch) clones ps4-switch-emu at the revision in `docs/SOURCES.json`, initialises its two
submodules, then runs that project's own container build: `setup-toolchain.sh`, `build-mesa.sh`, `build-eden.sh`.
It converts and statically checks the executable. Default uploads are text-only; `package: true` also
builds upstream's package and uploads that public-source output for one day.
It never runs games or uses private assets.

### Output cache (synthetic safety checks passed; actual reuse pending)

Run [46694069941](https://github.com/the-drk/orbis-switch/actions/runs/46694069941)
passed seven synthetic helper tests and workflow safety checks in 14 seconds.
No emulator build, real output-cache restore or console execution occurred.

- `cache_only: true` is the default: an exact cache miss stops before compilation.
  The explicitly approved baseline build 46694549465 populated the cache with
  `cache_only: false`; cache-only reuse passed run 46699860320. The channel-pointer
  fix changes inputs and therefore requires a separate corrected build/cache.
- Key includes source/submodule pins, runner OS/architecture, converter helper,
  cache helper and workflow. No partial-key fallback. Main-target caches are separate.
- Hash-verified allowlist retains original `eden-cli` (including debug information),
  OELF, EBOOT and three public build/conversion/source manifests. Original build
  commit survives restore. These public outputs are cached, not uploaded as normal
  artifacts; cache entries can expire or be evicted, so this is not permanent archival.
- A hit skips emulator, sysroot and Mesa compilation and conversion; import checks
  run again. Optional packaging may build its tool container, but not the emulator.
  Newly packaged OELF/EBOOT must byte-match cached checked outputs before publication.
- The upstream Dockerfile resolves floating apt/PacBrew/pip/converter inputs.
  An output hit preserves an earlier environment snapshot, not proof that today's
  resolved toolchain is identical. A different converter may block repackaging.
- `force_clean: true` bypasses restore and save; also disable `cache_only` to
  compile. It does not overwrite an existing immutable cache.
- Synthetic tests do not establish real cache reuse, symbol usability, packaging
  or console success. Exact-build symbols cannot be recovered by rebuilding and
  assuming original crash addresses still apply.

## Known differences from the main target (do not assume they share anything)

| | main target | this target |
|---|---|---|
| Toolchain | OpenOrbis + `orbis-sdk-v1`, LLVM 18 | OpenOrbis + PacBrew in a container, clang 21 |
| GPU driver | prebuilt Mesa RADV from `orbis-sdk-v1` | Mesa built from source with DolphinPS4 patches |
| Runtime | `orbis-compat` | DolphinPS4 runtime |
| Output | ELF, OELF, EBOOT checked; host PkgTool blocked by libssl | ELF 76.8 MB (11 PS4 libs: main's 9 plus libSceLibcInternal and libSceRandom); OELF 78.6 MB, EBOOT 60.4 MB, PKG 62.3 MB; static checks passed |

## Unverified assumptions in the workflow

- ~~Disk and time limit~~: the first passing run fit on a hosted runner and completed inside the limit.
- ~~Executable name~~: confirmed, `bin/eden-cli`.
- ~~Upstream scripts unchanged~~: they did not. DolphinPS4 has no executable files, so the workflow runs `chmod +x` on its
  scripts, toolchain wrappers and the ps4-switch-emu scripts (see BUILD-RESULTS).
- The upstream `eden/` submodule fetch works with `--depth 1` at the pinned commit.

## Gates before this target is trusted

1. Done once (run 46529446460). Keep recording every run in `BUILD-RESULTS.md`.
2. Conversion and SCE-aware decoding passed: 241 named undefined symbols vs main's 187; 11 libraries vs 9.
   The readelf count of 242 includes its unnamed undefined entry; the decoder compares named imports.
   Firmware export availability remains untested. Import checking is now a required workflow gate
   (workflow enforcement change awaits a future hosted run).
3. Package creation passed; independently inspect package contents/provenance before installation.
   See `docs/PSE-CORE-CONSOLE-TEST.md`; console runs still require separate approval.
4. Keep Pro GPU mode and fastmem at upstream defaults. Enabling either needs its own validated step.

## Handoff notes for the next session (human or AI)

- This file and the workflow came from a Claude session that could not push or launch Actions (no valid GitHub
  token). They were prepared as a patch for the owner to apply.
- Source facts used: ps4-switch-emu README and `docker/run.sh`, `scripts/build-eden.sh`, `scripts/build-mesa.sh`
  at the pinned revision. Eden4 comparison notes are in the separate `ps4-switch-fusion` workspace, not in this repo.
- Eden4's `tools/jit-harness` assumes Eden4's own layout (`eden/ps4/configure.sh`, `eden/.cache/cpm/...`) and its
  JIT changes under `DYNARMIC_PAGE_REUSE_TEST`; it will not run against either core without adaptation.
