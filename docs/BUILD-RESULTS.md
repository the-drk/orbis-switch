# Hosted validation results

## Package staging: run 46521132315 (f98b8a8): PASS

- Cache restored/hash-verified; build stages skipped. Runtime inspection job:
  40s; fresh host tests: 10s. Existing SCE import and SELF checks passed.
- Generated SFO read-back matches the declared development metadata: title ID
  ORSW00001, version 00.01, content ID IV0000-ORSW00001_00-ORBISSWITCH000000.
- Explicit package payload is EBOOT + 504-byte param.sfo + 5,242-byte original
  generated icon. The 623-byte GP4 descriptor lists only those three files.
- Staged EBOOT SHA-256 matches source:
  `8ab03172bab97fd02d72a4e1b92b5261b01fc2561924aadd976b95c49bd912be`.
  This is the newer cached clean build, not the older EBOOT hash recorded for
  run 46503533446; original cache provenance remains preserved.
- No PkgTool invocation/acceptance, PKG creation, title-ID collision check,
  user-data isolation or console execution established. Only text uploaded as
  workflow artifacts; private assets and system modules excluded.

## SCE import consistency: run 46513717737 (4c14403): PASS

- Host checks passed in 16s; full runtime/build/inspection job passed in 38m27s.
- SCE string-table decoding yields libkernel, libScePad, libSceUserService,
  libSceSystemService, libSceSysmodule, libSceNet, libSceGnmDriver,
  libSceVideoOut and libSceAudioOut (NEEDED names end in .prx).
- All 187 original undefined dynamic symbols match the converted NID multiset;
  every decoded import references valid module/library IDs. Basic SELF checks
  passed again. This is conversion consistency, not console export resolution.
- Cache missed and a fresh successful snapshot was saved. Compared restore keys
  with run 46512944994: build-input hash is identical (`522f1cb3...`), but host
  package/tool fingerprint changed (`7c45595f...` to `642b38bc...`). Thus the
  conservative environment key invalidated reuse, not the inspection-only edit.
  Exact package changes were not captured separately and are not established.
- No target execution, PKG generation or console test. Node action deprecation
  annotation was nonfatal; text provenance upload passed.

## Converted-output inspection: run 46512944994 (650b1ad): PASS

- Cache restored and verified; build stages skipped. Fresh host tests passed in
  9s and runtime/static-inspection job passed in 52s. Text manifests downloaded
  and reviewed; no local target execution or console test.
- SELF: header 1024 bytes, metadata 976 bytes, eight entries; declared and actual
  size both 55,370,784 bytes. Entry bounds/nonoverlap checks passed. Embedded ELF
  header and all ten program headers match the converted OELF.
- Converted OELF identifies x86-64, FreeBSD OSABI and OS-specific type 0xfe10,
  with Orbis-specific program headers and dynamic tags.
- Generic llvm-readelf prints unusual NEEDED strings (including `write` and an
  empty string), plus two INTERP entries and TEXTREL. These observations are not
  full Orbis import decoding or proof of corruption. Decode the SCE dynamic
  string/symbol tables and compare converter behavior before drawing conclusions
  or attempting fixes. Full import/loader compatibility remains unvalidated.
- This run passed its explicitly limited structural checks; it did not build a
  PKG, validate cryptographic signatures or resolve imports on a console.

## Cache reuse: run 46512287743 (5bc4b8f): PASS

- Exact-input cache restored; allowlisted output hashes verified and original
  build provenance preserved.
- Runtime, OpenSSL/FFmpeg and Eden build steps skipped as intended. Snapshot
  and save skipped on this cache hit. Fresh static inspection/staging passed.
- Host fixture/syntax checks passed in 23s. Runtime job passed in 51s versus
  21m52s for population run 46508404709: approximately 26x faster, 96% less time
  for these runtime jobs. Future times depend on runner/tool/cache availability.
- Only text workflow artifacts uploaded. Public executable outputs remain in
  the explicitly authorized Actions cache. No console or game test occurred.

## Cache population: run 46508404709 (5bc4b8f): PASS

- Initial exact-input lookup missed as expected; a full clean build ran.
- Host checks, runtime/dependencies, emulator linking and EBOOT inspection passed.
- Explicit public-output snapshot and Actions cache save passed. Runtime job:
  21m52s; host-tests: 10s. Downloadable artifacts remained text-only.
- This validates population, not reuse or a speedup. Follow-up run 46512287743
  tests restoration and build-stage skipping with unchanged inputs.

## Run 46483709631 (874993f)

- Host ownership fixture passed with AddressSanitizer and UndefinedBehaviorSanitizer.
- Runtime bootstrap failed before extraction/compilation: incorrect SDK archive
  hash borrowed from the earlier GTA4 repacked bundle manifest.
- Original release asset 572744939 is 92,454,676 bytes. GitHub release API digest
  and publisher checksum file both give SHA-256
  `f4f079a4df334b46a76996f895283904283d6a006f97102aafaa53d4ecfc9622`.
  Bootstrap pin corrected to this value; checksum enforcement remains mandatory.
- No runtime build, emulator build or hardware execution passed in this run.

## Run 46484301550 (fabfc6e)

- Host ownership fixture passed under both sanitizers again.
- SDK archive verification passed; pinned LLVM commit fetched successfully.
- Bootstrap stopped before CMake: the adaptation expected a Linux preprocessor
  guard, but LLVM 18.1.8 uses `__has_include(<sys/sendfile.h>)`.
- Correct the exact single guard to exclude Orbis, whose sendfile ABI differs
  from the four-argument Linux call used in this libc++ implementation.
- Update checkout to v5 to remove the Node 20 deprecation warning. That warning
  was not the cause of this failure.

## Run 46484688523 (8998c8f)

- Host ownership fixture passed with both sanitizers; expanded shell syntax
  checks also passed.
- SDK verification, LLVM fetch and corrected sendfile guard patch passed.
- CMake generated the runtime build and compilation began.
- libc++abi compilation failed with `No thread API` from libc++ `__config`.
  The toolchain undefines the FreeBSD platform macro; selecting the appropriate
  pthread backend explicitly needs investigation. No fix is validated yet.
- Overall run failed. No successful runtime build, emulator build, package or
  console result is established.

## Follow-up: comparison with published ports

The Eden4 runtime script explicitly sets `LIBCXX_HAS_PTHREAD_API=ON` and
`LIBCXXABI_HAS_PTHREAD_API=ON`. Our initial bootstrap omitted both while
undefining the FreeBSD macro used by automatic thread selection. Both options
exist in our pinned LLVM 18 CMake sources. Add explicit pthread selection and
keep threads enabled; validation pending. This imports a configuration choice,
not Eden4 core code or a claim that the rest of its toolchain is interchangeable.

Release API inspection confirms PKG assets for nx-on-orbis, Eden4 and
Orbis-EDEN. PS4 Switch Emu has no published release assets at inspection time.
Published binaries demonstrate packaging occurred; they do not by themselves
prove current clean-build reproducibility or correctness on our console.

## Run 46485907429 (713ae6a)

- Host fixture and script syntax checks passed again.
- Explicit pthread selection cleared the previous `No thread API` failure.
- Runtime compilation advanced to libc++ `random.cpp`, which included
  `/usr/include/linux/random.h` from the Linux runner and failed finding
  `asm/types.h`. Overall run failed; no complete runtime build passed.
- Add Clang `-nostdlibinc` to runtime flags to exclude host system include
  directories while keeping compiler builtin headers. Explicit SDK/compatibility
  include directories remain. This isolation change is pending validation.

## Run 46486346065 (baad33a): PASS

- Host ownership fixture passed with both sanitizers; script syntax checks passed.
- Public SDK verification and pinned LLVM checkout passed.
- PS4 libc++ and libc++abi static libraries built and installed successfully.
  Excluding Linux host system-header paths cleared the previous random.cpp error.
- Text provenance manifest uploaded successfully with source/tool versions and
  SDK/library hashes. Runtime binaries were not uploaded.
- Runtime job: 56 seconds; host-tests job: 19 seconds. Overall run succeeded.
- Artifact upload emitted a Node 20 deprecation warning; it did not fail.
- This establishes a cross-build foundation, not PS4 runtime execution, emulator
  linking, PKG validation or playable games.

## Run 46487214419 (da688a7): PASS

- Host ownership fixture passed under both sanitizers; shell syntax checks passed.
- Verified SDK and pinned LLVM C++ runtime cross-build passed again.
- Pinned OpenSSL 3.6.2 and FFmpeg cross-builds and installation passed. The
  dependency script checked libssl, libcrypto, libavcodec, libavfilter,
  libavutil and libswscale static archives were present and nonempty.
- Bootstrap and dependency text manifests uploaded successfully. No SDK,
  runtime libraries, private assets or package uploaded.
- Runtime/dependency job: 3 minutes 19 seconds; host-tests: 20 seconds.
- Node 20 artifact-action warning remains non-fatal.
- Complete emulator compilation/linking and hardware execution remain untested.

## Run 46489341511 (bbcedb0): FAIL

- Host checks, PS4 C++ runtime, OpenSSL and FFmpeg builds passed again.
- Eden archive SHA-256 verification and all 27 PS4 patches passed.
- Fetch script exited 141 after printing three commits: under pipefail,
  `git log --oneline | head -3` can terminate git with SIGPIPE when head closes.
  Core configuration and compilation were not reached.
- Replace with `git log -3 --oneline`; retain strict error handling. Retry pending.
- Text dependency provenance uploaded successfully despite core-step failure.

## Run 46490145131 (15f5b75): FAIL

- Host tests, runtime and dependency builds passed; Eden fetch and patching
  completed without the previous SIGPIPE failure.
- CMake started but SDK find_program could not find unversioned `llvm-ar`.
  The runner has llvm-ar-18; its matching unversioned aliases are in
  /usr/lib/llvm-18/bin. Add that directory to PATH in the core stage and
  preflight clang/clang++/llvm-ar/llvm-ranlib/ld.lld/ninja.
- A subsequent unset Ninja message occurred after the toolchain failure;
  do not treat it as an independently proven missing-package issue.
- Overall run failed before core configuration completed. Retry pending.

## Run 46490951330 (8c5331d): FAIL

- Host tests, SDK verification, C++ runtime, OpenSSL and FFmpeg builds passed.
- LLVM 18 PATH fix passed: core configuration completed and compilation reached
  `[1544/1545] Linking CXX executable bin/eden-ps4`.
- Fatal error: `ld.lld: error: unable to find library -llz4`. The link selected
  a bare system-library name rather than a built PS4 LZ4 archive. Eden's finder
  can accept host pkg-config metadata; the log alone does not establish exactly
  which metadata supplied this selection. Installing a Linux library is not a fix.
- Force `lz4_FORCE_BUNDLED=ON`, using Eden's checksum-pinned source
  `lz4/lz4@ebb370ca83` and its `lz4_static` target/matching headers. Disable the
  unused CLI. Build the archive first and record its hash/member list so later
  linker failures do not hide whether LZ4 itself built. Validation pending.
- Runtime job failed after 37m27s. Nullability warnings were not the fatal error.
  Executable linking, EBOOT creation, packaging and console execution did not pass.

## Run 46498464301 (28fa6a5): PASS

- GitHub API confirms both jobs completed successfully. The local watcher lost
  its API connection after five minutes; that was not a workflow failure.
- Host fixture/shell syntax, SDK verification, C++ runtime, OpenSSL and FFmpeg
  passed. Bundled `lz4_static` built and the emulator frontend linked successfully.
- Runtime job: 22m25s; host-tests: 11s. Text provenance upload passed.
- Downloaded text manifests confirm `build-eden/_deps/lz4-build/liblz4.a`,
  SHA-256 `3bc8be4fd768bf323e339edc085cb59c0d9f72804ed12edd1aa64a2a43f27d86`,
  with the five expected LZ4/xxhash object members.
- `build-eden/bin/eden-ps4`: ELF64 little-endian x86-64 PIE, with debug info,
  not stripped; entry `0x1A1F3C0`. SHA-256:
  `1ad9a97c4a928b69fef2dadad073e8e1f30e0ed68fe953df7c01ee1bdee767ed`.
- `file` reports interpreter `/libexec/ld-elf.so.1`. This intermediate ELF
  metadata is not proof of console loader compatibility. Imports/program headers
  and generated EBOOT need explicit inspection; no EBOOT manifest was collected.
- No binaries/PKGs uploaded, no installable package validated, no console run.

## Run 46503533446 (fe27891): PASS

- Host tests and shell syntax passed; runtime job passed in 19m47s, host job
  in 11s. All dependency builds and emulator linking passed again.
- Static inspection collected the ELF header, program headers, dynamic section,
  undefined dynamic symbols and the pinned SDK conversion/packaging CMake files.
- ELF NEEDED entries: libSceAudioOut, libScePad, libSceUserService,
  libSceSystemService, libSceSysmodule, libSceNet, libSceGnmDriver,
  libSceVideoOut and libkernel (all .so). No Linux library names appear in this
  dependency list; this does not establish per-symbol console availability.
- Intermediate ELF retains `/libexec/ld-elf.so.1`, 16-KiB-aligned LOAD segments,
  and a TLS segment with zero file size and 0x1138 memory size. The ELF is not
  the final console SELF; converted output still needs detailed inspection.
- SDK OELF: 74,991,144 bytes, expected ELF magic; SHA-256
  `fc3724074bd3cfb275b9d1e99ab2a87dd19b602fbf94dac497b7278f48faac0a`.
- EBOOT: 55,370,784 bytes, expected Orbis SELF magic 0x1D3D154F;
  SHA-256 `fb51e524a2f33c794a64f258bce8f2b719000b022e6db757dd5a583ae48b940d`.
- Minimal staging copied only the generated EBOOT. No param.sfo, icon, modules,
  ROMFS, private keys, firmware or games staged. Text manifests alone uploaded.
- Passing file signature/presence checks is not full SELF validation. Import
  resolution, package requirements, PKG generation and console tests remain open.

## ps4-switch-emu core build, first run on `claude/run-pse-core` (fa98936; run ID not recorded): FAIL

- Second-target workflow (`pse-core.yml`). Failed in the "Build container, PS4 sysroot and Mesa driver" step after
  the container image built; the only warning was Docker's `FromPlatformFlagConstDisallowed` (harmless).
- Cause: `scripts/setup-toolchain.sh` line 13 runs `vendor/DolphinPS4/toolchain/build-libcxx.sh` directly, and
  DolphinPS4 stores its scripts as git mode 100644 (no execute bit), so the shell returned
  `Permission denied` (exit code 126). Verified from the submodule's git index at the pinned commit.
  The compiler wrappers `toolchain/bin/ps4-cc` and `ps4-c++` have the same mode and would fail next.
- Upstream check: ps4-switch-emu's own build scripts are mostly 100755; the gap is in the DolphinPS4 submodule.
  No upstream fix was found; the workaround is workflow-side (`chmod +x` after fetching sources).
- Fix applied, awaiting validation: `chmod +x` on ps4-switch-emu `scripts/*.sh`, `docker/*.sh` and
  DolphinPS4 `toolchain/*.sh`, `toolchain/bin/*`. No build output, package or console result exists for this target.

## ps4-switch-emu core build, second run on `claude/run-pse-core` (d8423fa; run ID not recorded): FAIL (progressed)

- The toolchain step (`setup-toolchain.sh`) now passed, so the first `chmod +x` fix worked for `toolchain/`.
- New failure in `scripts/build-mesa.sh` line 45: it copies DolphinPS4's `scripts/`, `port/` and `toolchain/` to
  `/build/dps4-mesa` with `cp -a` (which keeps modes) and runs `/build/dps4-mesa/scripts/build-mesa.sh` directly;
  DolphinPS4's `scripts/*.sh` are also mode 100644 (the submodule has no executable files at all) -> exit code 126.
- Fix applied, awaiting validation: add `vendor/DolphinPS4/scripts/*.sh` to the workflow's `chmod +x`. Still no build output.

## ps4-switch-emu core: SCE import decode (commit c8f711e; run ID not recorded): PASS (static only)

- `scripts/inspect-orbis-imports.py` decoded the converted `eden-cli.oelf` with SCE-aware parsing.
- 11 needed libraries resolved by real name: libkernel, libSceAudioOut, libScePad, libSceSystemService,
  libSceGnmDriver, libSceVideoOut, libSceLibcInternal, libSceUserService, libSceSysmodule, libSceNet, libSceRandom.
- `PASS=241`: original undefined symbols match converted NIDs, all with valid library/module identities. `INSPECTOR_EXIT=0`.
- The converted-OELF undefined-symbol count printed by readelf in the earlier conversion run was not re-compared here;
  a 241 vs 242 difference, if any, is unverified.
- Not validated: console export availability, firmware 12.52 compatibility, runtime loading.
- For comparison, the main target had 9 libraries and 187 undefined symbols (adds no libSceLibcInternal/libSceRandom).
- Package build (`package: true`) still in progress when this was written; result to be recorded after the console test.

## ps4-switch-emu core: first console test (pkg from run 46591642986, sha256 3676fb05...20d4): BOOTS TO LAUNCHER

- Console: PS4 Pro, firmware 13.52 (owner-reported; earlier messages said 12.52, corrected), GoldHEN v2.4b18.12, fake PKG via Package Installer.
- Installed and launched. `boot-trace.log`: 7 system modules (SystemService, UserService, VideoOut, AudioOut, Pad, Net,
  Random) loaded with 0; 512 MiB flexible heap; `Core::System` constructed; CPU ~2078 MHz; Pro GPU mode off (console is a Pro);
  user service init 0; swap handler installed. The log ends there because the owner closed the app by hand.
- On screen: settings and the available-games list (launcher reached). No game, firmware, keys or homebrew were loaded.
- Observed: 1 ms timed waits late by ~0.8 ms on average (1.0 ms worst); no AVX2/BMI2/FMA on this CPU.
- Not tested: running any Switch software, GPU/Vulkan path under load, audio, input, performance. emulator.log, radv-ps4.log
  and crash.log were not reviewed.

## ps4-switch-emu core: second console test (same pkg, firmware 13.52): CRASH in GPU thread (SIGBUS), unmapped

- Guest startup was reached: `emulator.log` shows 4 GiB emulated DRAM, 512 GiB fastmem arena, Vulkan device created
  (AMD GCN4 minmax warning), HLE services (VI, AM, BSD, NVDRV) initialised, last line `nvdrv SetAruid`. Same last line
  in the previous run (`emulator.log.old`): the stop point is deterministic.
- `radv-ps4.log`: Gnm winsys initialised at GPU layout level 0 (base PS4: 2 SEs, 18 CUs), 21 buffer objects, 5 submits
  completed by the GPU (0 memory writes checked, no faults). `gpu-fault.txt` / `gpu-hang.txt` not present.
- `crash.log` (two identical crashes): `signal 10 (code 3)` thread `GPU`, fault address = rip = 0x9fd173 (ELF 0x5fd173),
  rax/rsi/rdx 0x40, rdi 1. Stack code addresses (ELF): 0x6c4109, 0x6b4ec5, 0x5625af, 0x1d812e9, 0x5a0206, 0x59f7cb.
- Not yet known: which function that is. The tested binary was not kept and builds are not reproducible, so the
  addresses cannot be mapped to a different build. The workflow now saves an `eden-cli` symbol table (names and addresses
  only) per run as `pse-core-symbols`, next to that run's .pkg; the next package/crash pair can be mapped.
- Benign log noise seen: `SetEdenPath` load/tas not directories, `cemuhookudp` unknown engine, BSD "Network isn't initialized".
