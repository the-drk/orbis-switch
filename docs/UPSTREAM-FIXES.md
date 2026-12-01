# Upstream comparisons

## Homebrew fault: uninitialized channel pointer

- Public-code equivalence run 46700463368 matched the entire original candidate
  `BufferCache<Vulkan::BufferCacheParams>::TickFrame()` function to cached symbol
  boundaries, despite differing whole-file hashes. Local-only correlation places
  the invalid read in its channel-dependent statistics. No runtime logs or selected
  crash addresses were sent to CI; it compared all public executable functions.
- Pinned ps4-switch-emu core `68e15e05` has `P* channel_state;` without initialization.
  `TickFrame` already checks for null for homebrew that creates no channels. The
  constructor does not set this inherited pointer; a garbage value bypasses the
  guard. Initialize it, rather than adding arbitrary pointer-range checks.
- Eden4 `fab246cb`, eden/src/video_core/control/channel_state_cache.h, already
  uses `P* channel_state = nullptr;`. Encore `a1001033`, headless/r23_channel_state_cache_ps5.h,
  applies the same change and identifies upstream Eden #4406. This is portable
  C++ initialization, not a PS5 ABI/SDK change. No PS5 runtime code imported.
- nx-on-orbis `11b2c656` and Orbis-EDEN `f004df1c` patch 0004 cover missing homebrew
  control metadata, shutdown order, program ID and fibers, not this pointer.
  ProsperoEden `b9198473` is their cited source for those fixes; none establishes
  initialization in this pinned second-target core. Texture/color changes are
  unrelated to the demonstrated pointer defect.
- Fix is scoped to this independent fork; preserve GPL notices and component
  policy files. No submission to upstream is authorized. Hosted header regression
  passed run 46701418779: original construction fails, patched construction passes.
  Full PS4 build and actual homebrew outcome still unvalidated.

## Inner payload allowlist failure (46601068769)

- DolphinPS4 `ff03f381e8e66cc0ee6105fb63d9a9726f1e85a5`, scripts/make-pkg.sh,
  unconditionally copies OpenOrbis samples/piglet/sce_module/*.prx. Pinned
  ps4-switch-emu packaging calls this helper with NO_RIGHT_SPRX=1; the two small
  PRX samples are separate from excluded right.sprx and optional Sony modules.
- nx-on-orbis `11b2c656` and Orbis-EDEN `f004df1c`, package-eden.sh, explicitly
  copy the same libc/libSceFios2 samples. Eden4 `fab246cb` runtime make-pkg.sh
  uses the same wildcard. These explain packaging, not firmware compatibility.
- Both ProsperoEden PS5 trees were checked; their deployment layout is not a
  PS4 PFS/module provenance fix. No PS5 assumptions imported.
- OpenOrbis `0a1aaf9dd4a92695538bdeb09fb056d06dd11725` provides the samples,
  dummy C implementations in src/modules, and GPLv3 license. Follow-up compares
  exact public sample bytes; familiar Sony-style names alone are not sufficient.

## Main host PkgTool libssl failure (run 46521879963)

Reviewed public packaging entry points during the merged-work audit:

- alechurri/nx-on-orbis `package-eden.sh`: Windows PkgTool.Core.exe; not a Linux
  host-runtime fix.
- xatyy/Eden4 `runtime/scripts/make-pkg.sh`: invokes its own toolchain PkgTool;
  no direct fix for the older SDK executable's Linux libssl discovery.
- ps4-switch-emu at `1c6066e8685829df884ba6de0bce39c45a663bbb`,
  `scripts/package-eden.sh`: delegates to pinned DolphinPS4 make-pkg inside its
  own container; this route produced a package in run 46591642986. Its separate
  environment is evidence for that target, not permission to mix SDK/runtime outputs.
- MrKitsune9/Orbis-EDEN `ci/70-package.sh`: executable or dotnet DLL fallback;
  no established compatible-host-runtime correction for this exact SDK binary.
- cualquiercosa327/ProsperoEden `tools/package-headless-native.sh` and
  niakw/ProsperoEden-Encore `tools/build-package.sh`: PS5 deployment/package flows,
  not a PS4 PkgTool libssl fix; no ABI/SDK assumptions imported.

Except for the pinned second target these were current HEAD reference checks,
not reproducible replacement-tool pins. No code or legacy host libraries imported.
Next main-package work must select and pin a supported tool/runtime environment
or source-built tool, then test packaging independently of emulator compilation.

On failures, review the four PS4 sources in SOURCES.json and relevant PS5 ports.
Record the relevant file, revision, finding and validation result here or in
BUILD-RESULTS.md. A similar error is a lead, not proof a patch applies to Orbis.

## Dependency build preparation

- nx-on-orbis / docs/BUILDING.md and Orbis-EDEN / ci/40-openssl-ffmpeg.sh:
  OpenSSL 3.6.2, FFmpeg c7b5f1537d, minimal video decoders and filters; PS4
  compiler wrapper with real link probes. Keep x86 assembly disabled for the
  initial source baseline, not as a performance recommendation.
- cualquiercosa327/ProsperoEden at
  b91984737a7482f2ba730334fb62ac389c6c8fa8:
  tools/build-headless-ffmpeg.sh uses the same FFmpeg pin and minimal decoder
  set. tools/ffmpeg-ps5-cc.sh performs real cross-target link probes and does
  not run them. Its PS5 SDK/triple/libc flags are NOT applicable to PS4.
- niakw/ProsperoEden-Encore discovered as an additional PS5 reference at
  25031a3f75a4e201c7aeb6e82a13c5e7b63ab300. No code imported from it.
- Eden4's explicit pthread options informed the runtime backend correction;
  hosted runtime build passed in run 46486346065.

The new dependency stage pins full OpenSSL/FFmpeg commits, builds with two jobs
on Actions and keeps host system headers excluded. Runtime libraries and SDK
are not uploaded; only text manifests are uploaded after success. No dependency
build or console behavior is claimed until its own validation passes.

## Core bring-up policy check

Before adding a core compilation stage, inspected the instructions at
https://raw.githubusercontent.com/eden-emulator/mirror/5f142c7926d0c7fcbbd0ce30794d72f638a43b2a/AGENTS.md
The pinned source prohibits AI-assisted work, including codebase searches,
debugging and documentation. The baseline therefore shares the policy issue
already identified in the newer embedded cores. No core implementation files
were inspected or edited in this step. No core build was launched.

The pin/hash were separately confirmed against ProsperoEden UPSTREAM.json at
b91984737a7482f2ba730334fb62ac389c6c8fa8. This does not resolve the workspace
instructions. Need an explicit user decision on instructions for their independent
fork, or a maintained base whose workspace policies allow this work. Do not
remove upstream policy files or submit prohibited contributions upstream.

The owner subsequently explicitly authorized AI-assisted integration in their
independent fork. AGENTS.md records this exception; upstream policy files remain
unchanged and no upstream contributions are authorized by this decision.

## Exit 141 during core fetch (run 46489341511)

Checked nx-on-orbis and Orbis-EDEN fetch scripts: both contain the same
`git log --oneline | head -3` pipeline under pipefail, not an upstream fix.
Eden4 and PS4 Switch Emu build scripts and both ProsperoEden release scripts
do not provide a matching fetch-path fix. The local change limits git itself
with `git log -3 --oneline`, removing SIGPIPE without suppressing real failures.
Source verification and patch application remain unchanged. Validation pending.

## SDK cannot find llvm-ar (run 46490145131)

nx-on-orbis puts its LLVM bin directory on PATH; the previously imported
Orbis-EDEN Linux adapter maps that tools directory to /usr/lib/llvm-18/bin.
Eden4 uses versioned PS4_AR and PS4 Switch Emu sets versioned CMake archive
tools explicitly. Both PS5 FFmpeg wrappers similarly add SDK tools to PATH,
but their SDK paths are not applicable here. Use the installed LLVM 18 bin
directory for this SDK's unversioned lookups and preflight tools before fetch.
This also avoids accidentally selecting another host clang version.

## Missing LZ4 at final link (run 46490951330)

- nx-on-orbis and Orbis-EDEN `configure-eden.sh` force bundled zstd/Boost/fmt,
  but not LZ4; they do not supply a fix for this runner's missing `-llz4`.
- Eden4's `eden/ps4/build.sh` has no explicit LZ4/bundled override. Its core
  contains the same LZ4 finder/CPM mechanism; no matching script fix found.
- PS4 Switch Emu's `scripts/build-eden.sh` and Linux libc++ variant use
  `CPMUTIL_FORCE_BUNDLED=ON`. Bundling applies here, but a package-specific
  override is narrower and preserves our validated OpenSSL/FFmpeg selections.
- Both ProsperoEden native build scripts force zstd/Boost/fmt but not LZ4.
  Encore additionally stages a CMake minimum-policy-only LZ4 fix for newer
  CMake. That is not the observed missing-library error; do not import it or
  PS5 SDK/ABI flags without a matching failure.
- Inspected pinned Eden `CMakeLists.txt`, `cpmfile.json`, `CPMUtil.cmake` and
  `CMakeModules/find/Findlz4.cmake`: `lz4_FORCE_BUNDLED` bypasses system lookup;
  `lz4_ADDED` aliases `lz4::lz4` to `lz4_static`. The source is checksum-pinned
  at `ebb370ca83`, with public headers provided by its target. Use this option
  and disable the unused LZ4 CLI. This is a PS4 source cross-build, not linking
  against a Linux host archive. Hosted validation is pending.

Validation: run 46498464301 (28fa6a5) passed. The bundled LZ4 archive and final
emulator ELF were generated and hashed in uploaded text manifests. This clears
the missing-library link error, not package or console validation.
