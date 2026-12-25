# Orbis Switch

**Working toward Switch emulation on a jailbroken PS4 Pro, one tested step at a time.**

Orbis Switch is an independent, experimental project built on
[nx-on-orbis](https://github.com/alechurri/nx-on-orbis), with selected tools from
Eden4, PS4 Switch Emu and Orbis-EDEN. We are starting from existing emulator work,
not writing a new Switch emulator from scratch.

> **Experimental, not ready for games.** No release package is available. The
> owner reports that the second-target test package installs and opens settings
> on PS4 Pro firmware 13.52, but homebrew stops and returns to the emulator menu.
> Game compatibility and improved performance have not been demonstrated.

**Priority game targets:** The Legend of Zelda: Tears of the Kingdom and
Super Mario Odyssey. These are goals, not supported/playable-game claims.

## Where we are now

| Area | Status |
|---|---|
| Source and credits | Starting source imported; upstream revisions and licenses recorded |
| Automated host test | Texture-ownership test fixture passed with memory/undefined-behavior checks |
| SDK download | Public SDK checksum verified successfully on GitHub Actions |
| PS4 C++ runtime | Static libc++ and libc++abi cross-build and installation passed |
| OpenSSL and FFmpeg | Pinned PS4 dependency builds and installation passed |
| Eden source preparation | Archive checksum and all 27 PS4 patches passed |
| Complete emulator build | PS4 frontend compilation and executable linking passed in hosted CI |
| EBOOT and static inspection | SDK output signatures and minimal EBOOT staging passed; console loading untested |
| Core integration policy | Owner authorized AI-assisted work in this independent fork only |
| Installable PS4 package | Second-target candidate passed package checks; main packaging blocked |
| Console tests and game performance | Owner reports second-target launcher works on PS4 Pro 13.52; homebrew fails; games unvalidated |

[View Actions runs](https://github.com/the-drk/orbis-switch/actions)
or read the [detailed build results](docs/BUILD-RESULTS.md) and the [TOTK PS4 Pro optimisation review](docs/TOTK-PS4-PRO-OPTIMIZATION-REVIEW.md).
Host tests run on a PC runner: passing them does **not** prove PS4 compatibility.

## What we are taking from each project

| Project | What is included here | Integration status |
|---|---|---|
| **nx-on-orbis** | Frontend, PS4 platform code, 27 Eden patches and build tools | Starting source baseline |
| **Eden4** | ARM64 CPU translation test harness and stress-test source | Reference only; not connected to our core yet |
| **PS4 Switch Emu** | Homebrew graphics, controller, audio, CPU and fast-memory tests | Reference only; not built here yet |
| **Orbis-EDEN** | Linux build-adaptation scripts | Reference for our hosted build setup |
| **Omni-Station by Olusen_Bg** ([source](https://github.com/OlusenBg/Omni-Station)) | Two Mesa/DRM patches and three log/profiling scripts | Applied by the second-target workflow when `omni_mesa_patches` is enabled (default on); console validation pending |

These are **not yet a tested combination of all emulators**. Experimental
patches will not be enabled just because they appear faster or compile.
See [integration details](docs/INTEGRATION.md), [Omni-Station notes](docs/OMNI-STATION-INTEGRATION.md), and [source revisions](docs/SOURCES.json).

## TOTK performance work

See [TOTK PS4 Pro optimisation review](docs/TOTK-PS4-PRO-OPTIMIZATION-REVIEW.md) for the public-source audit, compatibility findings, benchmark protocol and port priorities. Existing IPS/IPSwitch `.pchtxt` loading and the PS4 Pro install path are documented in [TOTK game patches](docs/TOTK-GAME-PATCHES.md). The bounded-filesystem-read prototype was withdrawn because it used the wrong IPC handler model. An ASTC chunked-decode patcher is now available behind the manual `totk_astc_chunked` build input (default off); exact-source application is checked, but PS4 compilation and console validation remain outstanding. Game-version-specific FPS++ patches remain unported.

## Pending validation

- **Fastmem miss diagnostic (`patches/pse/0011-fastmem-miss-diagnostic.patch`), not yet validated.** Core
  build [run 51762455094](https://github.com/the-drk/orbis-switch/actions/runs/51762455094) is in progress. It logs
  the fastmem `ClearCache()` count when a host fault has no patch site, which the b973980 console crash
  (SIGABRT in `FastmemCallback`) hit. It does not fix the crash. Test with fastmem on and check the count.

- **TOTK heap growth (`patches/pse/0010-ps4-grow-heap.patch`), partly console-observed.** Hosted build
  [run 51701126000](https://github.com/the-drk/orbis-switch/actions/runs/51701126000) passed and produced
  the package. An owner boot trace (1,262 s) shows no crash: the heap grew by 128 MiB twice and stayed
  flat. Open issues: a 20 s freeze at about 170–195 s when ASTC chunked decode starts, 8–17 fps, and free
  direct memory down to about 407 MiB. Details in docs/BUILD-RESULTS.md.

- **TOTK decode stall, step 1 and 2 (`patches/pse/0009-totk-decode-memory-limit.patch`), not yet built.**
  The 170–195 s freeze on the console is likely the GPU thread waiting for the decode worker after
  each large texture part. Step 1 adds a boot-trace line for each wait over 50 ms. Step 2 uploads
  finished parts without waiting and only blocks above 128 MiB queued. Validate by checking the
  trace lines and the frame gap.

- **TOTK GPU-thread crash (`patches/pse/0009-totk-decode-memory-limit.patch`), not yet built or
  console-tested.** Symbols for [run 51584484110](https://github.com/the-drk/orbis-switch/actions/runs/51584484110)
  place a console `std::bad_alloc` in `QueueAsyncDecodeChunked`. The patch waits for queued texture
  decodes above 64 MiB, leaves a texture blank instead of aborting when memory runs out, and fixes a
  buffer capacity left wrong after a failed allocation. Expect longer pauses while textures load.

- **TOTK texture memory (`patches/pse/0006-totk-safe-astc.patch`), not console-tested.** Your core
  decoded ASTC textures on the GPU to uncompressed RGBA8. Omni-Station reports TOTK running out of
  memory that way. For TOTK only, textures are now decoded on the CPU in the background and
  recompressed to BC3, about 16 MiB at a time. Expect slightly lower texture quality, textures that
  appear late and more CPU work. Switches in `/data/switch-emu/`: `astc-stock` (old behaviour),
  `astc-safe` (use it for any game), `skip-inner-invalidation` (unmeasured renderer hack, off by
  default). The `totk_astc_chunked` option only has an effect with this background decoding. It is now on by default. Hosted compile passed in
  [run 51505954217](https://github.com/the-drk/orbis-switch/actions/runs/51505954217).

- **TOTK on PS4 Pro, two additions (nothing console-tested).**
  `patches/pse/0005-jit-cache-size-flag.patch`: put `64` in `/data/switch-emu/jit-cache-mb` to give
  guest CPU cores 0-2 a 64 MiB translated-code cache (no file: unchanged). Reason: a BOTW trace
  from 2 December showed cores 1-2 clearing their 32 MiB caches 70 times in 870 s. The earlier
  64 MiB test build later hit an allocation crash, so it is not on by default.
  [`tools/totk/`](tools/totk/README.md): a 1.4.3 timing patch that keeps the 30 FPS cap and reduces
  low-frame-rate slow motion; it does not raise the frame rate. Related port Omni-Station reports
  TOTK at about 8-10 fps, so do not expect it to be playable.
- **Dynarmic TotK/Jaguar patches (`0007-dynarmic-sharded-fastmem-map.patch`,
  `0008-dynarmic-jaguar-codegen.patch`)** adapted from
  [Omni-Station by Olusen_Bg](https://github.com/OlusenBg/Omni-Station): passed
  exact `git apply --check` together with `0004-fs-read-chunked.patch` against
  pinned `ps4-switch-emu-core` (`68e15e0`). Targets the `std::bad_alloc` seen in
  TotK console logs (by sharding `fastmem_patch_info` into 64 maps) and weak-CPU
  Jaguar throughput (register-to-register spills + `dirty_locs`). Wired as
  default-on inputs in `pse-core.yml`; hosted build and console testing pending.

- **Combined PS4 Pro build ([run 51418189951](https://github.com/the-drk/orbis-switch/actions/runs/51418189951)):**
  `PRO=1`, `omni_mesa_patches`, `totk_astc_chunked`, and `fs_read_chunked` passed
  all hosted gates (42m14s). Console logs reported *Super Mario Odyssey* running
  ~56 min without GPU hang/OOM at ~10 fps (in base PS4 1.58 GHz mode with
  `cpu-unsafe 0` and lock flags off) and *Tears of the Kingdom* hitting
  `std::bad_alloc`.

- **PS4 Pro + Omni-Station Mesa/DRM package built in
  [run 51410110503](https://github.com/the-drk/orbis-switch/actions/runs/51410110503):**
  `PRO=1` (`ATTRIBUTE 0x00800000`), `ac_ps4_drm-submit-lock.patch`, and
  `mesa-ps4-vtx-align.patch` passed all hosted build, conversion, import and
  packaging checks. Console execution on PS4 Pro remains unverified.

- **Chunked HLE FS reads (`patches/pse/0004-fs-read-chunked.patch`)** from
  [Omni-Station by Olusen_Bg](https://github.com/OlusenBg/Omni-Station) passed
  exact `git apply --check` against pinned `ps4-switch-emu-core` (`68e15e0`)
  and passed hosted build in run `51418189951`. Console validation pending.

- Staged [Omni-Station by Olusen_Bg](https://github.com/OlusenBg/Omni-Station)
  patches (`patches/omni-station/`) and diagnostic scripts (`tools/omni-station/`),
  plus follow-up notes for chunked FS reads, chunked ASTC decoding, async kernel-log
  writes and overflow heap-trim/last-resort OOM paths in
  [docs/OMNI-STATION-INTEGRATION.md](docs/OMNI-STATION-INTEGRATION.md).
  Wired into `pse-core.yml` behind `omni_mesa_patches` (default on); the patches
  are included in the build identity and provenance. Console validation remains pending.

- Diagnostic-only package preparation passed in
  [47055890704](https://github.com/the-drk/orbis-switch/actions/runs/47055890704),
  reusing the verified diagnostic build with no recompilation. Package metadata
  and inner-payload checks passed; console results remain unverified. This is
  not a BOTW crash-fix claim.

- Hosted full-runtime build of the allocation diagnostic: workflow now has an
  explicit opt-in input, default off, with separate cache identity and applied
  patch provenance. This build uses main's baseline JIT cache sizes, not the
  experimental larger-cache package tested with BOTW. Compilation/conversion
  passed in [run 46983432280](https://github.com/the-drk/orbis-switch/actions/runs/46983432280);
  no console package or logging success is claimed.

- BOTW allocation diagnostic patch: isolated host compilation/failure-path tests
  passed; not enabled in emulator builds. Full runtime compilation, PS4 log-sink
  validation and console testing remain outstanding. See the
  [allocator review](docs/BOTW-ALLOCATION-REVIEW.md). No heap-size change or fix
  has been established.

## Progress log

- **Diagnostic package built and independently inspected.**
  [Run 47055890704](https://github.com/the-drk/orbis-switch/actions/runs/47055890704)
  reused verified outputs; package metadata, exact payload and matching EBOOT
  checks passed. This prepares allocation-failure evidence collection, not a
  confirmed crash fix. Console execution remains untested.

- **PS4-target allocation diagnostic build passed.**
  [Run 46983432280](https://github.com/the-drk/orbis-switch/actions/runs/46983432280)
  completed successfully with diagnostics enabled and packaging disabled. This
  validates the hosted build/conversion gates, not PS4 logging or a BOTW fix.

- **Allocation-failure reporter passed isolated host tests.**
  [Run 46982951563](https://github.com/the-drk/orbis-switch/actions/runs/46982951563)
  compiled the actual patched function and checked recursion, reporting limits,
  counter fields and failed memory queries with memory-safety checks. This does
  not validate the full PS4 runtime or fix the BOTW crash; package builds remain
  unchanged.

- **BOTW allocator review: diagnostic candidate prepared, runtime validation pending.**
  Confirmed the core builds its own allocator copy and compared related PS4/PS5
  memory changes. The [review](docs/BOTW-ALLOCATION-REVIEW.md) explains why heap
  enlargement is premature. A disabled diagnostic patch passes exact-source
  application/whitespace checks only; it is not a crash fix or console success.

- **Recovered the exact BOTW-tested build's symbols without rebuilding.**
  Hash verification passed in [run 46950155603](https://github.com/the-drk/orbis-switch/actions/runs/46950155603).
  The owner reports menu/cutscene progress followed by an allocation crash;
  initial static analysis points toward CPU translation, not a confirmed GPU
  fault. Root cause and a fix remain unverified; no game-playability claim.

We update this section after each verified success. Changes awaiting tests are
listed separately so a source edit is not mistaken for a working feature.

### Verified successes — November 30, 2026

- **Published the starting repository** with source provenance, upstream credits
  and component licenses. No keys, firmware or commercial games were uploaded.
- **Passed the imported texture-ownership fixture in six hosted runs** using AddressSanitizer
  and UndefinedBehaviorSanitizer. These checks help catch invalid memory access
  and undefined behavior in the test; they do not validate the complete renderer.
  [Evidence: run 46484301550](https://github.com/the-drk/orbis-switch/actions/runs/46484301550).
- **Reached PS4 runtime compilation.** The corrected file-copy compatibility
  patch applied and CMake generated the build. Compilation then exposed a
  separate thread-library configuration error; the runtime build is not passing.
  [Evidence: run 46484688523](https://github.com/the-drk/orbis-switch/actions/runs/46484688523).
- **Cleared the thread-backend compilation error** by explicitly selecting
  pthreads for both runtime libraries. Compilation advanced to a separate
  host-header problem; the complete runtime still does not build.
  [Evidence: run 46485907429](https://github.com/the-drk/orbis-switch/actions/runs/46485907429).
- **Built and installed the PS4 C++ runtime libraries successfully.** Excluding
  Linux system-header paths fixed the cross-build. Actions produced static
  libc++ and libc++abi libraries and uploaded a text manifest with source and
  library hashes. This verifies compilation, not execution on a PS4.
  [Evidence: run 46486346065](https://github.com/the-drk/orbis-switch/actions/runs/46486346065).
- **Built and installed OpenSSL and FFmpeg for PS4.** The pinned source builds
  passed alongside the C++ runtime and host checks. Actions uploaded text
  manifests containing source revisions and library hashes. This establishes
  dependency compilation, not emulator linking or console execution.
  [Evidence: run 46487214419](https://github.com/the-drk/orbis-switch/actions/runs/46487214419).
- **Verified the Eden archive and applied all 27 PS4 patches.** The core step
  then stopped on a logging pipeline before configuration, not a compiler error.
  [Evidence: run 46489341511](https://github.com/the-drk/orbis-switch/actions/runs/46489341511).
- **Configured and compiled through to the final emulator link.** Exposing
  LLVM 18's tools fixed SDK discovery. The build reached step 1544/1545, then
  failed because the linker could not find LZ4, a compression library. This is
  compilation progress, not a successfully built executable.
  [Evidence: run 46490951330](https://github.com/the-drk/orbis-switch/actions/runs/46490951330).
- **Built and linked the PS4 emulator frontend successfully.** Building the
  pinned LZ4 compression library for PS4 cleared the final-link blocker. The
  output manifest identifies an x86-64 ELF executable with debug information
  and records its SHA-256. Host tests and all dependency builds passed too.
  Only text manifests were uploaded; EBOOT/PKG validation and console execution
  are not established by this build.
  [Evidence: run 46498464301](https://github.com/the-drk/orbis-switch/actions/runs/46498464301).
- **Confirmed SDK EBOOT generation and minimal staging.** A second clean build
  passed, produced OELF and EBOOT outputs with the expected file signatures,
  and staged a copy of the EBOOT. Text evidence records program headers,
  imports and hashes. The ELF lists nine PS4-named library dependencies, not
  Linux library names. This is static inspection, not full import resolution,
  an installable package, or console-loader validation.
  [Evidence: run 46503533446](https://github.com/the-drk/orbis-switch/actions/runs/46503533446).
- **Verified build-cache reuse.** With unchanged build inputs, Actions restored
  and hash-checked the original outputs, skipped runtime/dependency/core builds,
  and passed fresh host tests and EBOOT inspection. The runtime job dropped from
  21m52s to 51s (about 26 times faster for this pair of runs). This speeds up
  development checks, not emulation on the console.
  [Evidence: run 46512287743](https://github.com/the-drk/orbis-switch/actions/runs/46512287743).
- **Passed basic SELF container checks using the cached build.** All eight
  entries are in bounds and nonoverlapping, the declared file size matches, and
  embedded ELF/program headers match the converted OELF. The job took 52s.
  This checks file structure, not console loading or complete import resolution.
  [Evidence: run 46512944994](https://github.com/the-drk/orbis-switch/actions/runs/46512944994).
- **Verified Orbis import conversion consistency.** The SCE-aware decoder
  resolved all nine dependency names correctly and matched all 187 original
  undefined symbols to converted NIDs with valid library/module references.
  Generic LLVM's odd strings were not the names in the SCE string table.
  This does not prove symbol availability on any console firmware.
  [Evidence: run 46513717737](https://github.com/the-drk/orbis-switch/actions/runs/46513717737).
- **Verified the public PS4 SDK archive and fetched the pinned LLVM source.**
  An incorrect initial SDK hash was corrected using both the publisher's checksum
  and GitHub's asset digest. Verification now passes without bypassing checks.
  [Evidence: run 46484301550](https://github.com/the-drk/orbis-switch/actions/runs/46484301550).

- **Passed minimal package-staging checks.** Generated SFO values read back
  correctly, the GP4 descriptor lists only EBOOT/metadata/icon, and the staged
  EBOOT matches its source hash. Host tests and existing static checks passed;
  the cached runtime job took 40s. PkgTool has not yet accepted or built this
  descriptor, and this is not an installable package or console result.
  [Evidence: run 46521132315](https://github.com/the-drk/orbis-switch/actions/runs/46521132315).

### Verified successes — December 1, 2026

- **Built the ps4-switch-emu core on hosted CI (second target).** The pinned
  ps4-switch-emu core (fastmem, multi-core, a PS4 Pro GPU experiment off by default)
  built in its own container, including its Mesa GPU driver. The text manifest
  records the pinned source revisions and an `eden-cli` x86-64 ELF with debug info
  (SHA-256 `7cde70d8...e611`). Two earlier attempts failed on missing execute
  permissions in a submodule; see `docs/BUILD-RESULTS.md`. This shows the code
  compiles and links, not that it runs on a PS4 or is faster than the main target.
  [Evidence: run 46529446460](https://github.com/the-drk/orbis-switch/actions/runs/46529446460).
- **Inspected the second target's ELF.** A re-run (run ID not recorded) added size, header,
  required libraries and an undefined-symbol count to the manifest: 76,793,504 bytes,
  11 PS4-named library dependencies (the main target's 9, plus `libSceLibcInternal`
  and `libSceRandom`), 242 undefined dynamic symbols. This is static inspection of an
  intermediate ELF, not import resolution, a SELF/EBOOT or a console result.
- **Converted the second target's ELF to an OELF and EBOOT on hosted CI.** The
  `create-fself` conversion succeeded (OELF 78,568,256 bytes; EBOOT 60,381,968 bytes with the
  expected Orbis SELF magic), and ps4-switch-emu's own check found exactly one read-write
  load segment, the condition whose violation makes a console refuse an app. No package was
  made and nothing but text was uploaded. Standard `llvm-readelf` could not decode the
  Sony-specific dynamic tags (garbled library names), so no import list came from this
  step. This is a file-format check, not a console load. Run ID not recorded; run of
  commit `0557fcd` on `claude/run-pse-core`.

- **Reviewed merged second-target results:** run 46591642986 passed comparison of
  all 241 named imports and produced a 62,259,200-byte PKG using upstream's
  packaging flow. This supersedes the earlier pending import/package status;
  neither firmware export availability nor console execution is established.
  [Evidence](https://github.com/the-drk/orbis-switch/actions/runs/46591642986).
- **Main data-isolation build passed before packaging failed:** run 46521879963
  built `/data/orbis-switch` into the frontend, passed static/staging checks and
  saved outputs before the host PkgTool `libssl` failure. No data migration or
  on-console isolation test occurred.
  [Evidence](https://github.com/the-drk/orbis-switch/actions/runs/46521879963).

- **Existing second-target package metadata independently checked in 20s**, with
  no rebuild or binary re-publication: recorded package hash/size, bounded regions,
  14 metadata entries, title ID SWEM00001/version 00.01, unset Pro attributes and
  512x512 icon header passed. Inner filesystem/EBOOT identity and console behavior
  remain unvalidated. [Evidence: run 46600338662](https://github.com/the-drk/orbis-switch/actions/runs/46600338662).

- **Second-target package contents checked:** the packaged executable matches its
  same-run build conversion, and the two included SDK modules exactly match
  pinned public OpenOrbis samples. The five-file inner payload matches the explicit
  allowlist. No rebuild or console execution.
  [Evidence: run 46601941661](https://github.com/the-drk/orbis-switch/actions/runs/46601941661).

- **Second-target cache safety checks passed** in a 14-second hosted job: seven
  synthetic tests checked saving, restoring, original build identity and rejection
  of damaged/unexpected files. Workflow checks confirmed safe cache-only defaults.
  This prevents accidental full builds; actual emulator cache reuse and debug-symbol
  usability remain pending because no second-target cache has been populated yet.
  [Evidence: run 46694069941](https://github.com/the-drk/orbis-switch/actions/runs/46694069941).

- **Second-target cache populated:** the approved hosted build passed and saved
  outputs including the original ELF with debug information, avoiding future
  full builds for unchanged inputs. No package or console test was run.
  Cache-only reuse validation is running separately; old crash addresses must
  not be assumed to match this new build.
  [Build: run 46694549465](https://github.com/the-drk/orbis-switch/actions/runs/46694549465).

### Verified investigation — December 1, 2026

- **Corrected candidate built and packaged successfully.** Build, conversion,
  imports and package/conversion byte matching passed; corrected debug symbols
  and outputs are cached. Independent metadata/payload inspection also passed;
  PS4 confirmation remains pending.
  [Build 46706458193](https://github.com/the-drk/orbis-switch/actions/runs/46706458193) ·
  [Inspection 46711967368](https://github.com/the-drk/orbis-switch/actions/runs/46711967368).

- **Cache reuse passed without rebuilding** (2m32s), and public code comparison
  identified the failing buffer-cache function. A focused test reproduced the
  uninitialized-pointer defect and passed after initialization. This validates
  the small source fix in a host fixture, not PS4 homebrew execution.
  [Cache](https://github.com/the-drk/orbis-switch/actions/runs/46699860320) ·
  [Regression](https://github.com/the-drk/orbis-switch/actions/runs/46701418779).

### Implemented, awaiting PS4 build and console validation

- Homebrew candidate fix initializes the channel pointer, matching Eden4. The
  original header failed the focused hosted test; the patched header passed with
  memory checks. PS4 build/package passed; console confirmation remains pending.
  Changed source cannot reuse the old executable as a corrected build.
  [Test: run 46701418779](https://github.com/the-drk/orbis-switch/actions/runs/46701418779).

- Crash investigation: the no-build comparison matched the complete failing
  buffer-cache function against cached symbols. This identified a specific
  uninitialized-pointer defect, not general PS4 GPU failure. No console fix claimed.
  [Comparison: run 46700463368](https://github.com/the-drk/orbis-switch/actions/runs/46700463368).

- Second-target workflow hardening: import consistency is now a required gate,
  package output must exist with the expected file signature, and binary upload
  names one exact file. These enforcement changes await a future hosted run;
  no full rebuild was launched just to review existing evidence.
- Main-target PkgTool is blocked by its host runtime's missing usable `libssl`
  (run 46521879963). No legacy-library download or speculative workaround added.
   Main-target package-content inspection and console tests remain pending.

- Replaced original-machine paths in the main build configuration with paths
  relative to this repository. Some inherited packaging/reference scripts still
  need adaptation.
- Full converted-OELF import resolution and deeper SELF validation remain
  open. Package metadata and required runtime assets need review; only a minimal
  EBOOT copy has been staged, not an installable PKG.
- Converted-OELF metadata capture and basic SELF bounds/embedded-header checks
  passed. The SCE-aware decoder resolved the dependency strings and verified NID
  consistency; actual console export availability remains untested.
  See the [package requirements review](docs/PACKAGING-PLAN.md)
  for metadata, public test assets, module restrictions and title-ID decisions.

### Current stage

The runtime, OpenSSL, FFmpeg and bundled LZ4 builds pass, and the emulator
frontend compiles and links successfully. Static ELF metadata inspection,
SDK output signature checks and minimal EBOOT staging passed. Next is converted
executable/import validation and review of package metadata/runtime requirements.
The second target passed independent package-content inspection. The owner
reports installation and launcher/settings startup on PS4 Pro 13.52; homebrew
returns to the menu with a repeatable fault in the graphics-processing thread.
The precise failing function remains unknown because the original debug-symbol
ELF was not retained. Raw console logs remain local. Main packaging stays blocked.
The artifact upload step emitted a Node 20
deprecation warning, but completed successfully; it was not a build failure.

The owner explicitly authorized AI-assisted core integration for this independent
fork. Upstream policy files remain intact; no prohibited upstream contributions
will be submitted. Launcher startup is user-reported; homebrew and games remain unvalidated.

Failed attempts and their causes remain in [build results](docs/BUILD-RESULTS.md).

## What comes next

1. **Finish the build foundation:** cross-compile the C++ runtime and required libraries.
2. **Build the emulator:** retain the exact source revisions and debug symbols.
3. **Create and validate a PS4 package:** check its executable and contents before installation.
4. **Test small homebrew programs:** CPU execution, known screen colors, controller input and audio.
5. **Prove stability:** repeat a 15-minute homebrew session with bounded memory use and clean exit.
6. **Measure a lighter game:** compare frame pacing, emulation speed, audio gaps and memory use.

Performance work comes after a repeatable baseline. Enhanced PS4 Pro GPU mode and
experimental fast memory access are not enabled as accepted defaults. Performance
reported by the original projects is **not** a result from this repository.

### TOTK and Super Mario Odyssey priorities

1. **Dynarmic JIT and multicore execution:** validate translated CPU execution,
   scheduling and thread correctness before measured tuning.
2. **Vulkan/RADV compatibility:** establish correct rendering and identify required
   guest GPU features versus the PS4 driver's actual capabilities.
3. **Shader compilation and caching:** validate shader translation, then persistent
   cache versioning/invalidation and frame-time behavior during compilation.
4. **Memory allocation and fastmem:** measure memory use and allocation failures;
   keep experimental fastmem opt-in until fault handling and mappings are proven.
5. **Accurate GPU synchronization:** validate fences, barriers and CPU/GPU ordering;
   do not trade correctness for apparent speed with unvalidated synchronization hacks.

No game compatibility or performance result is established. Any later game testing
requires locally supplied lawful assets and separate console-test approval; private
assets and raw console logs stay out of GitHub and CI.

## Building and testing

The manual [bootstrap workflow](.github/workflows/bootstrap.yml) currently runs a
host ownership test and attempts PS4 C++ runtime, OpenSSL, FFmpeg and core builds. It
uploads only text build manifests, **not an emulator package**. It does not run
games or use private assets.

The owner authorized public-source executable outputs in Actions cache storage.
Only an explicit allowlist is cached: ELF/OELF/EBOOT, build provenance text, and
two SDK CMake text files. No games, keys, firmware or raw console logs are cached.
Caches are not private in a public repository. Main-target artifacts remain text-only;
the second target's explicit `package: true` option publishes its PKG for one day.

An exact key covers build scripts, frontend, patches, toolchain, workflow and
installed host package/tool versions. No partial-key fallback is used. On a hit,
all cached file hashes are checked before reuse, original build provenance is
preserved, and dependency/core builds are skipped. Host tests and static inspection
run again. Inspection-script/documentation edits do not invalidate the cache;
build-input or installed-tool changes do. Cache hashes detect corruption, not
independent authenticity or reproducibility.

Select **Force clean build** when dispatching the workflow to bypass both cache
restore and save. Use this periodically to check clean-build reproducibility.
There is no fixed two-hour expiry: GitHub may evict caches; misses rebuild safely.
The first cache-enabled run must build once to populate the cache.

When a build/test fails, we check the four PS4 source projects and relevant PS5
ports for existing fixes before adding workarounds. See [upstream comparisons](docs/UPSTREAM-FIXES.md).

The inherited [build guide](docs/BUILDING.md) describes the original upstream
setup, not a finished build procedure for this project. Do not run the reference
scripts blindly; they can contain machine-specific paths and cleanup commands.

## Files and documentation

- [Build results and failures](docs/BUILD-RESULTS.md)
- [Integration status](docs/INTEGRATION.md)
- [Four-repository audit](docs/REPOSITORY-AUDIT.md)
- [Exact source revisions](docs/SOURCES.json)
- [Original nx-on-orbis README](docs/NX-ON-ORBIS-README.md)

The inherited `docs/STATUS.md`, technical notes and installation guide describe
**upstream history**, not tests or releases completed by Orbis Switch.

## Private files and project boundaries

No keys, firmware, commercial games, SDK binaries, Sony system modules or built
homebrew executables are included. Keep privately dumped assets, captures and raw
console logs local; do not commit or upload them to Actions.

This project uses AI assistance and is not endorsed by Eden, Nintendo, Sony or
the source projects. Do not submit AI-generated work to upstream projects that
prohibit it. The Eden4 embedded core and PS4 Switch Emu core are not vendored here;
their workspace policies must be reviewed before any future integration.

## Credits and license

Thanks to Alejo / alechurri, xatyy, ps4-switch-emu contributors, MrKitsune9,
Eden/yuzu, Dynarmic, ProsperoEden, DolphinPS4, OpenOrbis, orbis-ports, Mesa,
LLVM, switchbrew and the other component authors.

GPL-3.0-or-later, with component-specific licenses preserved.
See [LICENSE](LICENSE), [NOTICE.md](NOTICE.md) and the licenses within `reference/`.
