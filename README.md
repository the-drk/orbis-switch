# Orbis Switch

**Working toward Switch emulation on a jailbroken PS4 Pro, one tested step at a time.**

Orbis Switch is an independent, experimental project built on
[nx-on-orbis](https://github.com/alechurri/nx-on-orbis), with selected tools from
Eden4, PS4 Switch Emu and Orbis-EDEN. We are starting from existing emulator work,
not writing a new Switch emulator from scratch.

> **Not ready to install or play yet.** There is no release package from this
> project. The emulator has not been built or tested on a console here, and we
> have not demonstrated improved game performance.

## Where we are now

| Area | Status |
|---|---|
| Source and credits | Starting source imported; upstream revisions and licenses recorded |
| Automated host test | Texture-ownership test fixture passed with memory/undefined-behavior checks |
| SDK download | Public SDK checksum verified successfully on GitHub Actions |
| PS4 C++ runtime | Static libc++ and libc++abi cross-build and installation passed |
| OpenSSL and FFmpeg | Pinned PS4 dependency builds and installation passed |
| Eden source preparation | Archive checksum and all 27 PS4 patches passed |
| Complete emulator build | Configuration and compilation reached final link; blocked by missing LZ4 library |
| Core integration policy | Owner authorized AI-assisted work in this independent fork only |
| Installable PS4 package | Not reached |
| Console tests and game performance | Not tested by this project |

[View Actions runs](https://github.com/the-drk/orbis-switch/actions)
or read the [detailed build results](docs/BUILD-RESULTS.md).
Host tests run on a PC runner: passing them does **not** prove PS4 compatibility.

## What we are taking from each project

| Project | What is included here | Integration status |
|---|---|---|
| **nx-on-orbis** | Frontend, PS4 platform code, 27 Eden patches and build tools | Starting source baseline |
| **Eden4** | ARM64 CPU translation test harness and stress-test source | Reference only; not connected to our core yet |
| **PS4 Switch Emu** | Homebrew graphics, controller, audio, CPU and fast-memory tests | Reference only; not built here yet |
| **Orbis-EDEN** | Linux build-adaptation scripts | Reference for our hosted build setup |

These are **not yet a tested combination of all four emulators**. Experimental
patches will not be enabled just because they appear faster or compile.
See [integration details](docs/INTEGRATION.md) and [source revisions](docs/SOURCES.json).

## Progress log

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
- **Verified the public PS4 SDK archive and fetched the pinned LLVM source.**
  An incorrect initial SDK hash was corrected using both the publisher's checksum
  and GitHub's asset digest. Verification now passes without bypassing checks.
  [Evidence: run 46484301550](https://github.com/the-drk/orbis-switch/actions/runs/46484301550).

### Implemented, awaiting validation

- Replaced original-machine paths in the main build configuration with paths
  relative to this repository. Some inherited packaging/reference scripts still
  need adaptation.
- Force the pinned LZ4 source to build as a PS4 static library with matching
  headers, rather than accepting a system package. Disable its unused command-line
  program and build/check its archive before the emulator. Retry pending; only
  text manifests are uploaded.

### Current stage

The runtime, OpenSSL and FFmpeg dependency builds pass, and core configuration
and compilation reached the final executable link. The current blocker is a
missing LZ4 target library; the bundled-source fix is awaiting validation.
No emulator package or
console execution has passed yet. The artifact upload step emitted a Node 20
deprecation warning, but completed successfully; it was not a build failure.

The owner explicitly authorized AI-assisted core integration for this independent
fork. Upstream policy files remain intact; no prohibited upstream contributions
will be submitted. Core build validation remains pending.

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

## Building and testing

The manual [bootstrap workflow](.github/workflows/bootstrap.yml) currently runs a
host ownership test and attempts PS4 C++ runtime, OpenSSL, FFmpeg and core builds. It
uploads only text build manifests, **not an emulator package**. It does not run
games or use private assets.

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
