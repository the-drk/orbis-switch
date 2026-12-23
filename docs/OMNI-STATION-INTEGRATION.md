# Omni-Station integration notes

Source: **Omni-Station by Olusen_Bg** (<https://github.com/OlusenBg/Omni-Station>)  
Revision: `49a4d39233a7bc152d897663e3a56030b019a730` (`v1.0.0`, released December 23, 2026)  
License: GPL-3.0-or-later with GPLv3 section 7(b) attribution term (preserved in
`NOTICE.md`, `patches/omni-station/NOTICE-omni-station`, and
`tools/omni-station/NOTICE-omni-station`).

Omni-Station builds on the same `ps4-switch-emu` + `DolphinPS4` + Eden baseline
used by Orbis Switch's second target.

## Integrated now (pending build/console validation)

### Mesa and PS4 DRM patches (`patches/omni-station/`)
These two patches are not present in upstream `ps4-switch-emu/ps4-switch-emu/patches`:

- `ac_ps4_drm-submit-lock.patch` — Adds opt-in runtime flag files in
  `/data/switch-emu/` to reduce GPU-thread lock contention:
  - `radv-submit-unlocked`: Releases `dev->lock` during
    `sceGnmSubmitCommandBuffers` while keeping submission order with
    `ps4_submit_lock`.
  - `radv-submitdone-flip`: Calls `sceGnmSubmitDone` after flips and otherwise
    at most every 16 ms.
  - `radv-wait-seq`: Looks up the target submission sequence under lock once,
    then waits without holding `dev->lock`.
- `mesa-ps4-vtx-align.patch` — Treats misaligned typed vertex fetches on PS4's
  Liverpool GPU (GFX7) like GFX6 (splitting them into aligned per-channel loads
  and enabling VS prolog misalignment handling). Addresses corrupted UVs such as
  `R16G16` with 6-byte stride (for example, *Super Mario Odyssey*'s eyes).
  Revert with `/data/switch-emu/vtx-align-relaxed`.

These patches are wired into `.github/workflows/pse-core.yml` behind the
`omni_mesa_patches` dispatch input (default on). Their source hashes and the input
value are recorded in build provenance and included in the cache identity. The
build workflow must produce a fresh cache for this exact input set; the existing
cache is not reused across changed patch/workflow inputs. Console validation is
still required before any performance or compatibility claim.

### Diagnostic and profiling tools (`tools/omni-station/`)
- `analyze-logs.py` — Summarizes a PS4 `/data/switch-emu/logs/` folder
  (`boot-trace.log`, `samples.log`, `crash.log`).
- `jit-hot-blocks.py` — Disassembles the hottest JIT blocks from an
  `EDEN_JIT_DUMP` capture using `perf script` output.
- `summarize-samples.py` — Aggregates PS4 profiler `samples.log` entries per
  thread and symbolizes ELF addresses.

## Adapted C++ patch port

### Chunked ASTC array texture decode/upload (`tex-astc-chunked`)

The ASTC implementation from Omni-Station's `code/eden/src/video_core/texture_cache/` has been adapted by `scripts/pse-apply-totk-astc-chunked.py` for the pinned core revision `68e15e05f5c3bc19d20bd09fb2f32ce4fecc2e9c`. The manual build input `totk_astc_chunked` applies it at build time and defaults off. It adds bounded per-layer-range decoded/staging allocations, OOM reporting, shared completion accounting and cancellation for deleted images. The `/data/switch-emu/tex-astc-whole` file disables the chunked path. The exact-source application workflow passes; a C++ build and PS4 runtime A/B test are still required.

## Candidates for follow-up C++ patch ports

These remaining candidates live inside Omni-Station's modified `code/eden/` tree and should be
diffed against Orbis Switch's pinned `ps4-switch-emu-core` commit
(`68e15e05f5c3bc19d20bd09fb2f32ce4fecc2e9c`) before porting as patches:

1. **Chunked HLE file reads (`fs-read-chunked`)** —
   `src/core/hle/service/filesystem/fsp/fs_i_storage.{h,cpp}`, `fs_i_file.{h,cpp}`.
   Reads 8 MiB+ requests in 4 MiB chunks straight to guest memory instead of
   allocating one full-size host buffer. Disable flag: `fs-read-unchunked`.
2. **Async kernel-log writer (`trace-klog-copy`)** —
   `externals/ps4sup/crashlog.cpp`. Moves kernel-log copies off the calling
   thread to avoid ~25 ms stalls per line. Disable flags: `trace-klog-sync`,
   `no-trace-klog`, `trace-klog-early-off`.
4. **Overflow heap trimming and OOM last-resort paths** —
   `externals/ps4sup/dps4/ps4_dlmalloc.c` and `ps4_runtime.cpp` (`heap-trim`,
   `heap-last-resort`, `heap-final-step`, opt-in `malloc-fast-tls`). Directly
   relevant to Orbis Switch's BOTW allocation-failure investigation.
   *(Note: do not overwrite `ps4_runtime.cpp` blindly; compare against
   `patches/pse/0003-allocation-failure-diagnostics.patch` and upstream
   `DolphinPS4` / `ps4-switch-emu-core` first.)*
5. **Desktop launcher preview/test harness** — `code/tools/ui-preview/` and
   `code/tools/menu-test/` (builds `status_screen.cpp` and `ps4_menu.cpp` on a
   desktop host with C++20 `clang++`).

## PS4 Pro development preference

Orbis Switch development now prefers **PS4 Pro (`PRO=1`)**:
- `scripts/package-eden.sh` sets `param.sfo` `ATTRIBUTE 0x00800000` (enabling
  Pro clocks: 2.13 GHz CPU vs 1.6 GHz base, plus Pro GPU/memory exposure).
- Output path with `PRO=1` is
  `out/experimental/IV0000-SWEM00001_00-SWITCHEMU0000000-PRO.pkg`.
- In `/data/switch-emu/gpu-pro.txt` on console: `0` = base PS4 layout,
  `1` = 4 SEs / 36 CUs (base raster), `2` = 4 SEs / 36 CUs + Pro raster setup
  (lower the level if a GPU hang occurs).

## Public repo check: *Super Mario Odyssey* & *Tears of the Kingdom*

- **`niakw/ProsperoEden-Encore`** (updated Dec 23, 2026) — Currently focused on
  Switch 2 / Ampere (`fc27/ns2`) and PS5; its recent changes are not directly
  applicable to PS4 Pro Switch 1 emulation.
- **Public user-side game mod repositories** (NOT bundled in Git, CI, or `.pkg`):
  - `Fl4sh9174/Switch-Emulator-Ultrawide-FPS-Mods`
  - `theboy181/switch-ptchtxt-mods`
  - `ADEMOLA200/Switch-Emulator-Mod-Database`
  These provide user-installed dynamic FPS / aspect-ratio / patchtxt mods.
  On a CPU-bound PS4 Pro, dynamic FPS mods help keep game speed consistent
  when running below 30/60 fps — they do not make the Jaguar CPU faster.
  The biggest real FPS/stability levers remain emulator-side: PS4 Pro clocks
  (`PRO=1`), `ac_ps4_drm-submit-lock.patch`, `mesa-ps4-vtx-align.patch`,
  and follow-up ports of Omni-Station's async kernel-log and heap-trim fixes.

