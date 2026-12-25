# Hosted validation results

## TOTK decode-drain build (0009 step 1–2) — run 51748136202 (b973980): PASS build, console crash with fastmem on

- Core build and package `pse-core-pkg` (61,643,288 bytes) and `pse-core-provenance` produced.
  Patch check run 51748137799: PASS. Hosted checks only; not a console result.
- Console test with fastmem re-enabled (`no-fastmem` removed), radv lock flags on, TotK 1.5 update:
  crashed at about 71 s. Crash log: SIGABRT on `CPUCore_1`, faulting RIP in JIT code, not eboot.
- Emulator log (`4d9fd37d`): guest null-address accesses from `EX-King.nss` (`Unmapped Write64 @ 0x20`
  at 21 s, read bursts 26–31 s, instruction fetch at `0x0` at 31.6 s). At 38.5 s,
  `FastmemCallback` reached `UNREACHABLE`: a host fault in JIT code did not map to a registered fastmem
  patch site, so dynarmic aborts instead of taking the callback path.
- Symbolized (run 51761932187, `pse-crash-symbolize-b973980.yml`): the stack holds
  `SigHandler::SigAction` (exception_handler_posix.cpp) → `A64EmitX64::FastmemCallback` →
  `AssertFatalImpl`, so the SIGSEGV handler reached the fastmem callback, found no patch site, and
  aborted. Stack scanning is not a full unwind; the other frames are noise.
- The decode-drain trace lines did not appear in any uploaded log, so the 170–195 s stall is unresolved.

## TOTK heap growth build (0010) — run 51701126000 (3b626f6): PASS, console run observed

- Full core build with patches 0001, 0003–0010, `package=true`. Core build and package
  artifact `pse-core-pkg` (61,643,291 bytes) produced. Hosted checks only; not a console result.
- Host test run 51700950805 (growable heap, `scripts/test-pse-heap-grow.py`): PASS. Patch check
  run 51700950808: PASS.
- Owner console boot trace (`41494c28-boot-trace_1`, 1,262 s): no crash. Heap grew by 128 MiB at
  121 s and 163 s (overflow 768 MiB) and stayed flat after. Frame rate 8–17 fps. One freeze from
  about 170–195 s (no presents for ~20 s) that starts when ASTC chunked decode turns on at 157 s.
  Free direct memory settled at about 407 MiB. Not confirmed that this trace is from this exact
  PKG; match its hash before treating it as a result for run 51701126000.
- Still open: the 170–195 s stall, the thin direct-memory margin, and whether TotK reaches the
  game world and stays stable beyond 21 minutes.

## TOTK heap exhaustion, 0009 build — run 51624900871 (a8f5988): PASS build, console FAIL

- Build and package passed. Console boot trace (`2a459c49`): the 0009 ASTC decode guard handled a
  42 MB allocation failure, but the app then crashed at about 193 s with `std::bad_alloc`. Main
  heap was 502/512 MiB and overflow 378–418/512 MiB while about 1 GiB of direct memory was free.
  The heap-growth patch (0010) was added for this.

## TOTK texture memory build — run 51505954217 (339035d): PASS

Full compile with patches 0001, 0004, 0005, 0006, chunked ASTC on and the Omni-Station Mesa
patches. No package, no console run.

## Core builds with patch 0005, without and with chunked ASTC: PASS

Runs 51498601771 (`totk_astc_chunked=false`) and 51498625442 (`true`), both on `8c50a66`, full
compile, no package. First PS4 compile of patch 0005 and of the chunked ASTC patcher. No console run.

## TOTK PS4 Pro patch check — run 51497552260 (ad0a3cd): PASS

Timing hook tests in an ARM64 CPU simulator passed, and patches 0001, 0004 and 0005 applied in
order to the pinned core. No emulator compile (patch 0005 is **not yet compiled**), no game files,
no console run.
## Combined PS4 Pro + ASTC/FS/Mesa build — run 51418189951 (0b902f0): PASS

Full rebuild on `main` in 42m14s with `pro=true` (`PRO=1`, `ATTRIBUTE 0x00800000`),
`omni_mesa_patches=true`, `totk_astc_chunked=true`, `fs_read_chunked=true`
(`0004-fs-read-chunked.patch`), `cache_only=false`, `package=true`. All gates
passed. Artifact
[17702412778](https://github.com/the-drk/orbis-switch/actions/runs/51418189951/artifacts/17702412778)
(`IV0000-SWEM00001_00-SWITCHEMU0000000-PRO.pkg`, 61,643,290 bytes) and
provenance
[17702048583](https://github.com/the-drk/orbis-switch/actions/runs/51418189951/artifacts/17702048583).
Owner-forwarded console logs (kept private, not committed) showed *Super Mario Odyssey*
running ~56 minutes without GPU hang or OOM in base PS4 mode (`Pro mode 0 (has 0)`,
1.58 GHz, `cpu-unsafe 0`, lock flags off) at ~10 fps, and *Tears of the Kingdom*
hitting `std::bad_alloc` across `main`, `CPUCore_0` and `GPU` plus a `TextureDecoder`
fault.

## PS4 Pro + Omni-Station Mesa/DRM build — run 51410110503 (7b2408a): PASS

Full rebuild on `main` with `pro=true` (`PRO=1`, `ATTRIBUTE 0x00800000`),
`omni_mesa_patches=true` (`ac_ps4_drm-submit-lock.patch` +
`mesa-ps4-vtx-align.patch`), `allocation_diagnostics=false`, `cache_only=false`,
`package=true`. All gates passed: Mesa build with both Omni-Station patches,
emulator compile/link, OELF/EBOOT conversion, SCE import consistency check, cache
save, and PS4 Pro `.pkg` creation. Artifact
[17698310972](https://github.com/the-drk/orbis-switch/actions/runs/51410110503/artifacts/17698310972)
(`IV0000-SWEM00001_00-SWITCHEMU0000000-PRO.pkg`, 61,643,287 bytes) and
provenance
[17697399306](https://github.com/the-drk/orbis-switch/actions/runs/51410110503/artifacts/17697399306).
Console execution unverified.

## Baseline cache-only package build — run 51258618802 (fc35acb): PASS

Requested cache-only packaging on `main` with `allocation_diagnostics=false`,
`cache_only=true`, `package=true`. Completed in 3m46s with a verified cache hit
and no emulator rebuild. Base-PS4 package `IV0000-SWEM00001_00-SWITCHEMU0000000.pkg`
(61,643,280 bytes; artifact
[17632335229](https://github.com/the-drk/orbis-switch/actions/runs/51258618802/artifacts/17632335229))
and provenance artifact
[17632335222](https://github.com/the-drk/orbis-switch/actions/runs/51258618802/artifacts/17632335222).
Emitted Node.js 20 deprecation annotation for `actions/cache/restore@v4` and
`actions/upload-artifact@v4`. Console execution unverified.

## Allocation diagnostic packaging — run 47055890704: PASS

Requested cache-only packaging with `allocation_diagnostics=true`,
`cache_only=true`, `package=true`. No recompilation is authorized by this run:
cache miss must stop it. Original runtime provenance from run 46983432280
confirms the diagnostic patch hash
`61b4f27ae6efde96f76543f5d91d67388af445662698e92d00cb27a7f7503904`.
Packaging must reconvert to byte-identical inspected OELF/EBOOT before upload.
Completed in 6m26s with a verified cache hit and no emulator rebuild. Downloaded
package passed local read-only metadata and inner-payload inspection: exact
five-file allowlist, EBOOT matches original cached conversion, both SDK modules
byte-match pinned public OpenOrbis samples. Package size 62,259,200 bytes;
SHA-256 `ea99b9e38faf2b97385901b83dae9b24199ec58789bf35398148bedfbf080f1c`.
Artifact: https://github.com/the-drk/orbis-switch/actions/runs/47055890704/artifacts/15695740555
This is a diagnostic candidate using baseline JIT
caches, not an established BOTW fix or like-for-like larger-cache comparison.

## Allocation diagnostic full-runtime build — run 46983432280 (18bcd8f): PASS

Explicitly enabled `allocation_diagnostics=true`, `cache_only=false`,
`package=false`, four compile jobs. The local watcher lost its network connection;
subsequent GitHub status verification confirmed completion with `success`. Uses main's
baseline JIT caches, not the larger-cache BOTW-tested branch. Intended gates:
PS4 toolchain compilation/link, OELF/EBOOT conversion and static import checks.
The workflow completed successfully. No installable package requested; no
console/log-sink validation inferred.

## Isolated allocation-failure reporter — run 46982951563 (c1114e7): PASS

- Exact pinned public runtime fetched; diagnostic patch context/application passed.
- Actual patched reporter compiled in a host fixture with AddressSanitizer and
  UndefinedBehaviorSanitizer (memory/undefined-operation checks).
- Simulated failures verified independent reporting despite prior unrelated errors,
  recursive-log suppression, eight-report limit, main/overflow fields, unpublished
  overflow size handling, failed flexible-memory query and zero/maximum requests.
- Job completed in 23 seconds. No game files or private logs used. No full runtime
  build, PS4 logging validation, package or console test. Diagnostic remains disabled
  in emulator builds; no BOTW fix established.

## Tested-symbol recovery — run 46949674145: FAIL (cache scope)

No build or console execution. The exact cache for tested package run
46742587839 exists on `jit-cache-64mib`, but a recovery dispatched on `main`
cannot restore a sibling branch's cache. Recovery was dispatched from the cache's
own branch as run 46950155603; recovery passed. This is a workflow scope issue,
not a compiler/runtime failure; no emulator workaround or upstream fix applies.

## Exact tested symbols recovered — run 46950155603: PASS

Restored the branch-scoped cache without rebuilding or executing the emulator.
Locally downloaded ELF SHA-256 is
`0cdc16e9f4a50185b7ea6310f4400058bd176cf28975d67dc9fb1399ea099bc2`,
matching tested run 46742587839's original provenance. Local static symbol
inspection places several candidate stack values in Dynarmic block/terminal
emission and Xbyak jump-label handling. These are stack-scan candidates, not
a verified unwind or proof of which allocation failed. Heap exhaustion,
fragmentation, allocation size and the larger-cache patch's contribution remain
unresolved. No runtime change or new console test.

## Owner-reported BOTW outcome — tested run 46742587839

Owner reports reaching the menu/cutscene, then an unhandled allocation exception
on a CPU emulation thread. This package includes the experimental larger JIT
caches for cores 1 and 2. Allocation cause remains unverified; matching symbols
are being recovered before choosing changes. Raw console logs remain private.

## Corrected candidate independent inspection — run 46711967368 (c43f129): PASS

Reused corrected PKG without rebuilding. Metadata checks and exact five-file
payload passed; packaged EBOOT matches run 46706458193 conversion. Both included
SDK modules byte-match pinned public OpenOrbis samples. No unexpected files.
Console installation/homebrew outcome for this corrected package remains untested.

## Corrected homebrew candidate — run 46706458193 (0da51e2): PASS

- Approved corrected build/package completed in 25m21s. Applied the one-line
  channel initializer with patch hash recorded; build/conversion/import gates passed.
- Saved a separate corrected output cache with original debug-symbol ELF. Packaging
  reconversion byte-matched the checked cached OELF/EBOOT before publication.
- One-day PKG: 62,259,200 bytes, SHA-256
  `bd2674e6f20d0912805c4c72cc9d0a9264cdac72bd875636670c0e13c1e7713f`.
  EBOOT: `ff4d219c90bd7f309e4356dace38c9d751026d09637f411bd1d3dc38e907a10f`.
- Independent inner-payload inspection pending. No console execution; this does
  not establish that the reported homebrew crash is fixed on PS4.

## Homebrew channel initialization — run 46701418779 (e307626): PASS

- Hosted 10s test compiled the actual pinned channel header with minimal type and
  container stubs. The original header compiled, then failed the expected empty
  channel assertion on prefilled storage (SIGABRT), reproducing the defect.
- One-line pointer initializer patch applied with context checking. Patched header
  passed three storage patterns, null-state and later binding checks with host
  AddressSanitizer/UndefinedBehaviorSanitizer enabled. Lifecycle methods are stubbed;
  this is construction coverage, not full GPU emulation or thread/lifetime coverage.
- Expected negative-control failure is part of a passing regression job, not a
  failed emulator build. No full corrected build, package or console test launched.
  Cache key now includes patch hashes; old cached executable is not a fixed build.

## Second-target cache reuse — run 46699860320: PASS

Cache-only run completed in 2m32s, restored and verified original output hashes,
skipped toolchain/Mesa/emulator builds and conversion, then passed import checks.
No package or console execution. This validates reuse, not a homebrew crash fix.

## Public code/symbol equivalence — run 46700463368 (c96475c): PASS

In 46s, restored verified cache and independently checked the fixed original public
package, then compared executable functions. Entire code segment differs, but the
complete buffer-cache TickFrame function byte-matches at the same location. This
supports local identification of the failing function without uploading any raw
runtime logs. It does not prove every source/debug line maps or establish a fix.

## Second-target cache population — run 46694549465 (40f4513): PASS

- Explicitly approved one-time build completed in 25m37s with `cache_only=false`,
  `force_clean=false`, `package=false`. Build, conversion and import gates passed.
- Saved exact public output cache (57,873,149 compressed bytes), including original
  76,793,504-byte ELF reported as containing debug information and not stripped.
  Original build commit: `40f45139b7e73d356578f79ba0f5ba870ecdbac3`.
- ELF SHA-256: `661e8f4abe18ccb25dbdca68639a0518dcea8c5d10bd5a566187ee633d1a5fba`.
  EBOOT SHA-256: `5dddb3e2ced408773f4ef6f67f88dc48e4786011d8b63d115e20c30466c24213`.
  This differs from the installed original candidate: do not apply old crash
  addresses to these symbols without proving relevant code equivalence.
- No package generated/published or console execution. Cache-only reuse check
  launched separately as run 46699860320; result pending.

## Owner-reported console outcome — December 1, 2026

- Second-target candidate from run 46591642986 installs and opens launcher/settings
  on PS4 Pro firmware 13.52, according to the owner. Homebrew launcher `.nro`
  stops and returns to the emulator menu; no console restart was reported.
  Exact homebrew filename/version remains unknown.
- Local review indicates a repeated invalid-pointer read in the graphics-processing
  thread, not established GPU hardware failure. Original ELF debug data was not
  retained; the packaged executable lacks the needed section/debug tables.
  No exact failing function or root cause established. No raw logs published.
- This is a limited user report, not stable homebrew/game validation or a result
  for the separate main target. No repeat console test requested.

## Second-target cache safeguards — run 46694069941 (233888c): PASS

Exact-output caching, original debug-ELF retention and default cache-only stopping
are implemented. A separate hosted synthetic check passed in 14 seconds: seven
tests covered round-trip preservation of original build identity, corrupted/missing
files, absent original ELF, unexpected files, allowlist and provenance validation.
Workflow parsing confirmed cache-only default, stop-on-miss ordering, exact-key
restore and compile/conversion skip gates. No emulator code was compiled or run.
No real second-target cache exists yet; population requires an explicitly chosen
build. Actual cache reuse, debug-symbol usability and packaging remain untested.
Neither synthetic checks nor cache availability prove console success.

## Inner payload inspection: run 46601941661 (fb773c5): PASS

- Reused the existing fixed candidate; no emulator rebuild, repackaging, binary
  re-publication or target execution. Envelope/metadata checks passed again.
- Parsed outer PFS and the inner five-file payload: eboot.bin, version.txt,
  sce_sys/keystone, sce_module/libc.prx and sce_module/libSceFios2.prx.
- EBOOT matches the same source run's conversion manifest:
  `f4759880c7ed427db78f149187ab2ed598dc05df26ed2c48ce61bbdbad09330e`.
- Both SDK modules match fixed hashes AND exact bytes fetched from public
  OpenOrbis commit `0a1aaf9dd4a92695538bdeb09fb056d06dd11725`.
  No unexpected runtime files; version.txt is 00.01 plus newline.
- Corrects the prior inspector's mistaken allowlist, not the package contents.
  Signature authenticity, firmware exports, installability and console behavior
  remain unvalidated. No console approval inferred from a static pass.

## Inner payload inspection: run 46601068769 (685b26f): FAIL (allowlist)

- Read-only PFS parsing succeeded and packaged EBOOT matched the same-run
  conversion SHA-256 `f4759880c7ed427db78f149187ab2ed598dc05df26ed2c48ce61bbdbad09330e`.
- The intended allowlist was wrong: SFO/icon live in outer PKG metadata, while
  inner PFS contains EBOOT, version.txt, keystone and two SDK sample modules:
  sce_module/libc.prx (3424 bytes), libSceFios2.prx (3200 bytes).
- Pinned DolphinPS4 make-pkg.sh copies these from OpenOrbis samples/piglet.
  OpenOrbis contains matching-name public source dummy implementations under
  src/modules/libc and src/modules/libSceFios2. This is not yet byte provenance.
- Follow-up requires byte equality against pinned OpenOrbis public samples,
  plus their independently fixed hashes, before allowing those two files.
  It does not permit arbitrary console modules. Hosted revalidation pending.

## Existing PKG metadata: run 46600338662 (c33467f): PASS

- Inspection-only job passed in 20s; reused the existing public candidate from
  run 46591642986 after checking source run/commit/repository. No compilation,
  repackaging, binary re-publication or target execution.
- SHA-256 `3676fb052e37174cdc4e9a1d0c2097895d86a136ff325765b0fd632c39dc20d4`
  and declared size 62,259,200 bytes matched. Package table/body/PFS bounds and
  14 unique metadata entries passed the independent parser.
- Public SFO: PS4 Switch Emu, SWEM00001, APP_VER/VERSION 00.01, CATEGORY gd,
  ATTRIBUTE 0 (no Pro attribute); content ID matches the expected candidate.
  Icon PNG header reports 512x512; SHA-256
  `c307f7faab92d4d22e706e65bb546d9cb67e5c41798e6afd388439ed97f35ce4`.
- Does NOT enumerate/decrypt PFS payload files, compare packaged EBOOT, validate
  complete PNG data or cryptographic signatures, or prove installability/runtime.
- Text artifact upload passed; Node 20 deprecation annotation was nonfatal.

## Merged-work evidence review (no new build dispatched)

### Main run 46521879963 (94bc739): FAIL at host packaging

- Emulator build, conversion, import/SELF checks and minimal staging passed.
  The compiled frontend now selects `/data/orbis-switch`; console behavior is untested.
- Cache snapshot records original build commit `94bc7399b6f4f29760597c43980c1f20e5b03e46`.
  New EBOOT SHA-256: `7405f8aacf3b057134ec9c55f68e69716456c5157044687746c530898b597124`.
- `package-tool-manifest.txt`: `No usable version of libssl was found`; PkgTool aborted
  at ci-package.sh line 27. Tool SHA-256:
  `7a96c138aaa5d36a2c39817c9febd27aafb4d9c64086a75f3672eaff81da8e5f`.
  This is a host packaging-tool runtime failure, not an emulator link failure.
- The completion watcher was cancelled by server restart; the Actions run itself failed.
  No candidate package or console result. See UPSTREAM-FIXES for comparison findings.

### Second target run 46591642986: PASS (hosted only)

- Downloaded and reviewed text provenance, not console logs or private assets.
- `pse-imports-manifest.txt`: `PASS=241` named undefined symbols match converted
  NIDs with valid library/module identities; `INSPECTOR_EXIT=0`. Eleven libraries,
  compared with main's nine and 187 imports. The decoder skips unnamed entries,
  unlike the earlier readelf UND row count of 242.
- `pse-pkg-manifest.txt`: package script exit 0; expected CNT signature;
  `IV0000-SWEM00001_00-SWITCHEMU0000000.pkg`, 62,259,200 bytes, SHA-256
  `3676fb052e37174cdc4e9a1d0c2097895d86a136ff325765b0fd632c39dc20d4`.
- This verifies reported package creation, not independent payload inspection,
  firmware export availability, installability or execution. Upstream title/data
  identity remains SWEM00001 and `/data/switch-emu`; collision review is required.
- Branch-only follow-up `fa15c87` also records the 241-import pass. Its temporary
  push-trigger workflows were not merged. Tracked Python bytecode was preserved.
- New workflow enforcement (required import gate, nonempty expected PKG/signature,
  exact upload path) is implemented but not yet hosted-validated. No 25-minute
  rebuild launched solely for these checks. Output reproducibility is not established.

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

## ps4-switch-emu core build (second target), first run on `claude/run-pse-core` (fa98936; run ID not recorded): FAIL

- Failed in "Build container, PS4 sysroot and Mesa driver" after the container image built (the only warning,
  Docker's `FromPlatformFlagConstDisallowed`, is harmless).
- Cause: `scripts/setup-toolchain.sh` line 13 runs `vendor/DolphinPS4/toolchain/build-libcxx.sh` directly, and
  DolphinPS4 stores its scripts as git mode 100644, so the shell returned `Permission denied` (exit code 126).
  Verified in the submodule's git index at the pinned commit.
- Upstream check: ps4-switch-emu's own scripts are mostly 100755; DolphinPS4 has no executable files at all.
  No upstream fix found; the workaround is a `chmod +x` in the workflow.

## Second run (d8423fa; run ID not recorded): FAIL (progressed)

- The toolchain step passed. New failure in `scripts/build-mesa.sh` line 45: it copies DolphinPS4's `scripts/`,
  `port/` and `toolchain/` to `/build/dps4-mesa` with `cp -a` (modes kept) and runs the copy's `build-mesa.sh`,
  which is also mode 100644 -> exit code 126.
- Fix: also `chmod +x` `vendor/DolphinPS4/scripts/*.sh`.

## Run 46529446460 (47efae9): PASS

- Toolchain, Mesa driver and emulator builds all passed on a hosted runner; the text manifests were uploaded.
- Source manifest: ps4-switch-emu `1c6066e8685829df884ba6de0bce39c45a663bbb`, submodules `eden`
  `68e15e05f5c3bc19d20bd09fb2f32ce4fecc2e9c` and `vendor/DolphinPS4` `ff03f381e8e66cc0ee6105fb63d9a9726f1e85a5`
  (all as pinned in `docs/SOURCES.json`).
- Output: `./bin/eden-cli`, ELF 64-bit LSB PIE, x86-64, dynamically linked, with debug info, not stripped;
  SHA-256 `7cde70d81f607d3e5ebf945ec825e10632394acd063bca51e70807441eb8e611`. Size, imports and program
  headers were not collected in this run.
- This is compilation and linking only. No EBOOT/package was made, nothing was loaded on a console, and no
  performance or compatibility result exists for this target. Its imports have not been compared with the main target.

## ps4-switch-emu core build, re-run with ELF inspection on `claude/run-pse-core` (cb1b9c8; run ID not recorded): PASS

- Same pinned sources; the new inspection step ran and was uploaded as text.
- `./bin/eden-cli`: 76,793,504 bytes; ELF64 x86-64, type DYN, entry 0x20, 10 program headers, 5,519 section headers
  (debug info); SHA-256 `d6669001f681af7896a4fe04d70a3cb846644998b0614c97dfce96486b1b157f`.
- The SHA-256 differs from run 46529446460 (`7cde70d8...`) for identical source pins, so this build is not
  bit-for-bit reproducible between runs (cause not investigated).
- NEEDED (all `.so`): libSceVideoOut, libSceAudioOut, libScePad, libSceSystemService, libSceGnmDriver, libkernel,
  libSceLibcInternal, libSceUserService, libSceSysmodule, libSceNet, libSceRandom. Compared with the main target's
  nine, all nine appear here; this target also needs libSceLibcInternal and libSceRandom.
- 242 undefined dynamic symbols (`llvm-readelf-21 --dyn-syms`, column "UND"). The main target's 187 were counted on
  its converted OELF with an SCE-aware decoder, so the two numbers are not directly comparable.
- Not established: whether those two extra libraries and the symbols resolve on any console firmware, the converted
  OELF/SELF, an EBOOT, a package, or any run on a console.

## ps4-switch-emu core: OELF/EBOOT conversion check on `claude/run-pse-core` (0557fcd; run ID not recorded): PASS

- `create-fself` (OpenOrbis create-fself f2da622, 2025-04-27, built from source in the container) exit 0, with the
  same PAID/authinfo values as ps4-switch-emu's `package-eden.sh`.
- `eden-cli.oelf`: 78,568,256 bytes, SHA-256 `2a8ba63373ba343905ce66bfd124a73cbf4ec93c4d20ee53f68e4d608ff6b324`.
  `eboot.bin`: 60,381,968 bytes, SHA-256 `eefcde2895f9fc51a3f6cc99b02714fb04ff7814879d3964f801939842ce7c5c`,
  SELF magic `4f153d1d` OK.
- ps4-switch-emu's `check-oelf.cmake`: segments OK (exactly one read-write PT_LOAD).
- OELF header: OS/ABI FreeBSD, type `0xfe10`, 10 program headers (including INTERP `/libexec/ld-elf.so.1`, DYNAMIC, TLS
  and three vendor-specific types 0x61000000, 0x61000001, 0x61000010), 5,519 section headers kept.
- llvm-readelf warned that SHT_DYNAMIC and PT_DYNAMIC disagree, and printed garbled NEEDED names (`sysconf`,
  `d_attr_init`, `_self`, ...). Same effect as recorded for the main target above: the names live in the SCE string
  table, not the standard one. Two fragments (`KernelIsNeoMode`, `ernelHasNeoMode`) look like truncated
  `sceKernelIsNeoMode`/`sceKernelHasNeoMode`, which would mean the build references PS4 Pro (NEO) mode queries;
  inferred from fragments only, not decoded.
- The 242 "undefined dynamic symbols" figure is the same as for the intermediate ELF (from section headers), so it is
  not an independent result.
- Third build of identical pinned sources: `eden-cli` SHA-256 `07b8dd0a77b6310d4dbd6777c7f3d72466524e8f3e10f227f5a2428626c466ac`
  (earlier `7cde70d8...`, `d6669001...`), same size 76,793,504 bytes as the second. Still not reproducible.
- The text manifest was ~938 KB because one section-to-segment line was ~930 KB; the script now trims long lines.
- Not established: SCE import resolution, firmware compatibility, SFO/icon/PKG, any console load.
