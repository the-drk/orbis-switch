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

These patches are **staged in `patches/omni-station/` and not yet wired into
`.github/workflows/pse-core.yml`**. Editing `pse-core.yml` changes the workflow
cache key (`hashFiles(..., '.github/workflows/pse-core.yml')`) and would
invalidate the existing cached `pse-core` build (run `51258618802`). Wire them
into a separate workflow or explicitly approved cache-busting build when ready
to test.

### Diagnostic and profiling tools (`tools/omni-station/`)
- `analyze-logs.py` — Summarizes a PS4 `/data/switch-emu/logs/` folder
  (`boot-trace.log`, `samples.log`, `crash.log`).
- `jit-hot-blocks.py` — Disassembles the hottest JIT blocks from an
  `EDEN_JIT_DUMP` capture using `perf script` output.
- `summarize-samples.py` — Aggregates PS4 profiler `samples.log` entries per
  thread and symbolizes ELF addresses.

## Candidates for follow-up C++ patch ports

These live inside Omni-Station's modified `code/eden/` tree and should be
diffed against Orbis Switch's pinned `ps4-switch-emu-core` commit
(`68e15e05f5c3bc19d20bd09fb2f32ce4fecc2e9c`) before porting as patches:

1. **Chunked HLE file reads (`fs-read-chunked`)** —
   `src/core/hle/service/filesystem/fsp/fs_i_storage.{h,cpp}`, `fs_i_file.{h,cpp}`.
   Reads 8 MiB+ requests in 4 MiB chunks straight to guest memory instead of
   allocating one full-size host buffer. Disable flag: `fs-read-unchunked`.
2. **Chunked ASTC array texture decode/upload (`tex-astc-chunked`)** —
   `src/video_core/texture_cache/texture_cache_base.h`, `texture_cache.h`.
   Splits 32 MiB+ ASTC array conversions into ~16 MiB layer ranges instead of
   allocating full decoded + staging buffers at once. Disable flag:
   `tex-astc-whole`.
3. **Async kernel-log writer (`trace-klog-copy`)** —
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
