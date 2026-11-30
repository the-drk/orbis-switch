# PS4 Pro Switch emulator: initial repository audit

Audit date: 2026-11-30. This is a source/documentation audit, not a console test.
No emulator build, synthetic execution, or console probe has been run.

## Revisions examined

| Repository | main revision | Assessment |
|---|---|---|
| alechurri/nx-on-orbis | 11b2c656c441a3efc0e6b465fa2b8277ffb0e045 | Best documented hardware baseline; patch-based Eden port, older public paired SDK |
| xatyy/Eden4 | fab246cbac93c7995aaf451dca83ae93ba0bd234 | Integrated Eden source, modern runtime, useful A64 JIT harness; late release changes not all console-tested |
| ps4-switch-emu/ps4-switch-emu | 1c6066e8685829df884ba6de0bce39c45a663bbb | Containerized build, separate core/runtime submodules, homebrew tests; enhanced-Pro driver experiments |
| MrKitsune9/Orbis-EDEN | f004df1c7a812cc65703d8f937d0bd12a6d06a58 | nx-on-orbis-derived patch stack, additional color experiments and Actions packaging |

All four use Eden/Dynarmic and Vulkan/RADV. Their claims are not four independent
validations. README features and successful packaging do not establish game compatibility.

## Evidence and limitations

### nx-on-orbis

`docs/STATUS.md` records tests on PS4 Pro / firmware 12.02: MK8D races around
13-16 FPS, roughly 15-minute sessions, color errors and occasional loading failures.
The release executable itself was rebuilt with changed version strings, not retested.
The author reports ARM32 JIT execution as the principal CPU cost in this game.
The proposed 20-25 FPS ceiling is the author's estimate, not a measured result.

Important existing fixes: emulated TLS; 32-bit wchar libc replacements; lazy guest
backing; smaller fiber/JIT caches; bounded submissions for the driver's 2 MiB
flattening buffer; cache budgets and texture lifetime fixes. Experimental fastmem
encounters 16 KiB host / 4 KiB guest granularity, frequent fallback redirects and OOM.

Build scripts contain original-machine Windows paths. `configure-eden.sh` sources
an absolute `/c/Users/alejo/...` script. Linux adaptation is required before CI.

### Eden4

`docs/KNOWN_ISSUES.md` explicitly says late HOME/flip/controller changes were not
all console-tested. Software page tables replace fastmem; 4 GiB guest allocation
leaves around 480 MiB GPU headroom according to its architecture notes. Shader
disk cache is off. Enhanced Pro mode reportedly hung the GPU; packages use base mode.
Its A64 JIT harness is valuable but does not establish ARM32 correctness.

`eden/AGENTS.md` prohibits pushing/PRs and refers to an anti-AI policy. Do not
silently treat this repository as permitting AI contributions or submit upstream work.

### PS4 Switch Emu

README reports playable light 2D titles but the linked `COMPATIBILITY.md` returns
404 at this revision. Geometry/tessellation are skipped: visible output is not
full GPU correctness. `scripts/package-eden.sh` calls enhanced Pro support untested.
`scripts/build-mesa.sh` applies Pro and Hawaii workarounds even on its normal build
path; inspect runtime gating before using it as a conservative driver baseline.

Dockerfile downloads moving PacBrew packages and create-fself HEAD; several Python
tools are unpinned. Containerization alone does not make a reproducible build.
Core `main` examined separately: 68e15e05f5c3bc19d20bd09fb2f32ce4fecc2e9c.
This is not asserted to be the superproject's pinned gitlink revision.
Core AGENTS.md prohibits AI work. No core source modification or submission made.

### Orbis-EDEN

Extends the nx patch stack with many format/view color experiments, built-in Mii
fallback work and hosted build scripts. Inherited STATUS says swapchain ruled out;
nx STATUS instead says presentation was never tested. These contradictory notes
must not be resolved by assuming either diagnosis is established.
Actions caches mutable dependency/build trees; a green workflow alone does not
prove clean-build reproducibility or correct colors on hardware.

## Recommended engineering track

Use nx-on-orbis as the initial *hardware reference*, not a promise it will be the
best final core. Start a separate integration project; preserve all attribution,
GPL obligations and per-component licenses. Do not merge four patch sets wholesale.
Resolve contribution/workspace policies before choosing an AI-edited core fork.

1. Pin source, dependency and SDK revisions/hashes. Adapt nx build paths for hosted
   Linux. No WSL2/Docker requirement on the user's WSL1 laptop.
2. Produce a public-source-only build with ELF, EBOOT, manifest and validated PKG.
   Review module redistribution before uploading artifacts; exclude keys, firmware,
   games and proprietary modules. Give test packages a non-conflicting identity.
3. Keep enhanced GPU mode OFF initially. Base-mode on a Pro is a diagnostic choice,
   not proof the enhanced GPU works. Do not change firmware/BIOS/system settings.
4. Console acceptance: JIT/exception and page-boundary tests; Vulkan known-color
   presentation with readback; input and generated tone; original homebrew render
   loop. Confirm ARM64 and ARM32 separately before JIT optimizations.
5. Require a repeatable 15-minute homebrew session, finite memory growth, audio
   underflow metrics, frame-time percentiles and a clean exit/relaunch.
6. Only then test one legally owned light game using private local assets/logs.
   Record same scene/save/config, emulation speed separately from displayed FPS,
   cold/warm shader behavior, memory totals/largest free extents and audio gaps.
7. Optimize only a measured bottleneck: safe software-page-table paths first;
   alias fastmem later behind correctness tests and a memory budget. Avoid broad
   shader swizzle hacks and speculative enhanced-Pro driver changes.

## Current local state

- `../nx-on-orbis-work`: shallow reference checkout, unchanged.
- `../switch-ps4-work`: shallow PS4 Switch Emu superproject, unchanged; submodules
  not initialized, no core copied or edited.
- This audit preceded creation of Orbis Switch. See SOURCES.json and
  INTEGRATION.md for the subsequent source imports. No Switch package or
  executable CI workflow was created during that initial integration.
- GTA4 recovery Actions run 43631655544 completed successfully. Console performance
  of that package remains unverified; it is separate from this project.
