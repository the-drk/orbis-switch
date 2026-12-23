# TOTK optimisation review for PS4 Pro

**Status:** source audit complete. The bounded-filesystem-read prototype was withdrawn because it targeted the wrong HLE IPC handler model. A separate build-time ASTC chunked-decode patcher is now implemented against the pinned Eden texture-cache API and is opt-in (`totk_astc_chunked`, default off). It has passed source-application validation only; no PS4-target build or console result is claimed.

## Target and constraints

- Target: PS4 Pro, Orbis Switch second target, pinned `ps4-switch-emu-core` revision `68e15e05f5c3bc19d20bd09fb2f32ce4fecc2e9c`.
- First performance target: stable 30 FPS with correct game speed and frame pacing.
- Preserve GPU/CPU ordering, guest-memory coherency, physics, audio and save correctness.
- Keep game dumps, keys, firmware, saves and raw console logs outside Git and CI.

The PS4 Pro's CPU is a constrained x86-64 Jaguar design. Changes that save allocations, memory copies, lock waits and shader stalls are more realistic first targets than trying to force a 60 FPS game patch onto an emulator that cannot yet sustain its native 30 FPS target.

## Public sources reviewed

| Source | Relevant work | Portability assessment |
|---|---|---|
| [TOTK PC Recomp](https://github.com/valentderah/totk-pc-recomp) | Native-code optimisation, reduced render-thread work, texture streaming, batched shader-cache reads, pipeline persistence and frame pacing | Architectural reference only. It statically recompiles guest ARM64 code to x86-64; Orbis Switch executes guest code through Dynarmic JIT. Its generated-code patches are not drop-in JIT patches. |
| [TOTK PC Recomp architecture](https://github.com/valentderah/totk-pc-recomp/blob/main/docs/architecture.md) | Guest CPU, host thread scheduling, Vulkan/NVN replay, memory mirroring, asynchronous decode and presentation pacing | Useful for identifying subsystem bottlenecks and invariants. Its Windows Vulkan backend is materially different from PS4 RADV/GNM. |
| [TOTK FPS++ / Dynamic FPS collection](https://github.com/hoverbike1/TOTK-Mods-collection) | Hitch detection, smoothed game timestep, frame-rate caps, physics and cutscene fixes | Game-version-specific ExeFS patches, not emulator optimisations. Do not transplant offsets or assume compatibility with every TOTK update. |
| [TOTK mod setup notes](https://github.com/teqnic/TOTK-Mods-collection2/blob/main/SETUP.md) | Shader/pipeline cache, asynchronous shader build, ASTC decode, resolution and frame-cap trade-offs | PC emulator configuration notes; settings must be mapped to the PS4 backend and measured individually. |
| [Omni-Station](https://github.com/OlusenBg/Omni-Station) | PS4-oriented bounded filesystem reads, chunked ASTC array decode, submit-lock and memory-pressure work | Shares the PS4 Switch-emulator lineage. Exact core/source compatibility still must be checked before each port. |
| [PS4 Switch Emu development notes](https://github.com/ps4-switch-emu/ps4-switch-emu/blob/main/docs/DEVELOPMENT.md) | Per-thread sampler, frame timing, GPU wait share, shader build counts, fastmem faults and benchmark runs | Directly applicable measurement approach. |

## TOTK 1.4.3 build-specific patch research

The user's game version is 1.4.3. Public Dynamic 60 FPS v0.2.0 targets title `0100F2C0115B6000`, `main` Build ID `277178B7DBA1B6D4949A84778D4ABC58B31B34F5`, and an unmodified decompressed `main` SHA-256 of `1ff28d5d262419897f728f84e1954cefff95b14af645235e905d19f915ecf7d4`. It generates a full replacement `exefs/main`, not IPS/.pchtxt. The hook uses guest ARM generic timer registers, a 1/240–1/20 s timestep clamp, and 60 FPS-oriented cap patches. Its only reported gameplay validation is Linux x86-64 + repaired Ryujinx 1.3.3 + RTX 4090; below 20 FPS can slow gameplay, and several gameplay systems remain unvalidated. The PS4 ExeFS layering path can structurally load a `main` override, but Orbis Switch timer/JIT/cache/memory compatibility is unproven. Do not enable this patch on PS4 Pro until a PS4-specific build and runtime A/B test pass.

[AurelioB/totk-android's 1.4.3 runtime patch](https://github.com/AurelioB/totk-android/blob/cf3053379d021fdb4f48402de8576cf42d1b665a/games/totk/runtime/game_patches_v143.c) is another useful source for SHA-256 guarded patch sites, but its Android-specific runtime integration is not portable as-is.

## Existing game patch loader and TOTK timing mods

The pinned Eden core already supports `.ips` and `.pchtxt` NSO patches through `PatchManager::CollectPatches` / `PatchNSO`, matching the patch to the running `main` NSO Build ID. On PS4, the mod root is `/data/switch-emu/load/<TITLE_ID>/`; the exact TOTK folder layout and version caveats are in [TOTK-GAME-PATCHES.md](TOTK-GAME-PATCHES.md). No new patch-loader code is needed.

Public sources list 1.2.1 and 1.4.2 support in NX Optimizer, while the newer 1.4.3 dynamic 60 FPS kit is only validated on Linux/Ryujinx/RTX 4090. The latter is not a valid PS4 Pro recommendation. The first game-patch candidate should be a version-matched 30 FPS dynamic-timing patch, but it remains unselected until the user's exact update and `main` Build ID are known.

## What the TOTK game mods actually do

FPS++ / Dynamic FPS modifies the game's own timing logic. Hitch detection and timestep smoothing can keep simulation speed more consistent when frame delivery varies, but they do not make the PS4 CPU execute more guest instructions per second. A 30 FPS cap and a 30 FPS game-speed patch are separate mechanisms.

The collection includes patches for different game update IDs. Until the locally tested TOTK update is identified and the emulator's guest-code patch path is validated, these patches must remain references only. No version-specific game patch has been copied into this repository.

Resolution, shadow, LOD and FXAA mods change GPU workload or image quality. They are not universally faster: higher shadow/LOD settings can increase load, while overly aggressive resolution reductions can hide bottlenecks or cause visual defects. Any future game patch must be optional and measured at a fixed scene and resolution.

## Withdrawn candidate: bounded large filesystem reads

Omni-Station's TOTK notes identify large filesystem requests as a source of very large temporary host allocations. The ported design:

- switches to the bounded path for guest output buffers of at least 8 MiB;
- uses one reusable-at-call 4 MiB host chunk rather than a whole-request buffer;
- writes each completed chunk into the guest output buffer through `Core::Memory::Memory::WriteBlock`;
- retains the original CMIF handlers for smaller requests;
- preserves the IFile result and byte-count response, stops on short reads, and propagates backend errors;
- can be disabled on console with `/data/switch-emu/fs-read-unchunked`.

The initial prototype was removed from the build workflow and repository. It incorrectly introduced `HLERequestContext` handlers and raw `FunctionInfo` registrations into a core whose service layer uses typed CMIF signatures (`OutBuffer`, `Out`, and `D<&IFile::Read>`). It therefore cannot compile against the pinned core and must not be enabled. The original Omni-Station chunked-read implementation remains a design reference only.

**Potential benefit if correctly ported:** lower peak transient allocation and less allocation pressure during large reads. This is a memory/stutter-risk improvement, not a measured FPS increase.

## Implemented as an opt-in build-time patch: chunked ASTC array decoding

Omni-Station documents a TOTK ASTC array whose conversion can require roughly 169 MiB of decoded output plus roughly 162 MiB of staging storage when handled as one allocation. Its implementation divides conversion/upload into layer ranges of about 16 MiB.

The port is implemented in `scripts/pse-apply-totk-astc-chunked.py`, which targets the pinned Eden core revision `68e15e05f5c3bc19d20bd09fb2f32ce4fecc2e9c`. It adapts Omni-Station's ASTC array split to the pinned core's older `AsyncDecodeContext` and texture-cache APIs. It adds per-part decode accounting, out-of-memory handling, cancellation when an image is deleted during asynchronous decode, and a per-part staging upload. The patch is applied only when the manual build input `totk_astc_chunked=true` is selected; it defaults off. On console, `/data/switch-emu/tex-astc-whole` disables the chunked path.

The patcher has an automated exact-revision source-application check. That check does not compile C++, validate the `ConvertImage` layer offsets, or prove PS4 runtime behavior. Before enabling it by default, a PS4-target build and a controlled TOTK test must verify the following:

1. ASTC format and image-layout validation;
2. `UnswizzleImage` copy ranges and per-level/per-layer offsets;
3. `ConvertImage` output sizing for BC1, BC3 and uncompressed modes;
4. async decode lifetime, cancellation and image deletion;
5. staging-buffer upload order and completion accounting;
6. OOM failure handling and fallback to the existing whole-image path.

The existing renderer must never upload partially decoded layers as a complete image. Until these invariants have targeted tests, the whole-image path remains unchanged.

## CPU and GPU work: porting priorities

| Priority | Candidate | Why it matters | Required gate |
|---|---|---|---|
| 1 | Chunked ASTC decode/upload | Avoids very large decoded and staging allocations | PS4-target compile; exact layer/level equivalence; BC1/BC3/uncompressed tests; cancellation and OOM tests |
| 2 | Bounded filesystem reads (re-design required) | Could reduce peak temporary allocations during large reads | Re-implement through typed CMIF `OutBuffer` signatures; short-read/error tests; guest-memory coherency checks |
| 3 | Texture deswizzle scheduling | Can overlap CPU decode work with other work | Measure available worker cores; synchronous fallback on low core budget; no render-thread starvation |
| 4 | Shader/pipeline cache write batching | Reduces repeated disk writes and startup/play hitches | Verify cache format, atomic persistence, crash recovery and invalidation |
| 5 | RADV submit/wait contention | Reduces lock hold time around GPU submission | Already staged as Omni-Station patches and wired behind `omni_mesa_patches`; validate on console |
| 6 | Dynarmic hot-block/codegen tuning | Directly addresses guest CPU execution cost | Profile hot blocks first; preserve ARM64 flags, FP semantics, atomics and invalidation; compare differential tests |
| 7 | Frame pacing and present queue | Prevents late frames from shifting later presentation slots | Fixed-scene frame-time distributions and audio/video sync checks |

The PC recomp's native floating-point fast path, register-local caching and direct inter-module calls cannot be transplanted as source patches into Dynarmic. They are prompts for profiling Dynarmic's own x64 emitter and dispatch path, not evidence that changing its semantics is safe.

## Benchmark protocol

Use the same game update, save, scene, resolution, graphics accuracy, Pro GPU mode and shader-cache state for each A/B run. Record at least three runs after one warm-up.

Capture:

- average FPS and emulation speed;
- median, p95 and p99 frame time, plus frames over 33.3 ms and 50 ms;
- per-thread CPU samples, hottest JIT blocks and time in emulator/runtime/system code;
- GPU wait share, queue-submit/wait time, shader/pipeline builds and cache hits;
- free direct memory, largest allocation request, allocation failures and texture-cache usage;
- audio gaps, visible texture corruption, missing effects, freezes and crash state.

Do not compare a cold shader-cache run against a warm-cache run. Change one feature at a time. Keep the existing package and settings as the rollback baseline.

## Current claims and limitations

- The initial filesystem-read prototype was withdrawn because its handler API did not match the pinned CMIF service layer.
- ASTC chunked decoding is available as an opt-in build-time patcher; source application is checked, but PS4 compilation and runtime validation remain outstanding.
- No FPS++ game-code patch has been imported.
- No FPS gain, TOTK boot, playable state or console stability improvement is claimed.
- Host compilation and static patch application do not establish console behavior.

## References

- [TOTK Recomp release performance notes](https://github.com/valentderah/totk-pc-recomp/releases)
- [TOTK Recomp architecture](https://github.com/valentderah/totk-pc-recomp/blob/main/docs/architecture.md)
- [FPS++ / Dynamic FPS changelog](https://github.com/hoverbike1/TOTK-Mods-collection/blob/main/CHANGELOG.md)
- [Omni-Station development notes](https://github.com/OlusenBg/Omni-Station/blob/main/code/docs/DEVELOPMENT.md)
- [PS4 Switch Emu development notes](https://github.com/ps4-switch-emu/ps4-switch-emu/blob/main/docs/DEVELOPMENT.md)
