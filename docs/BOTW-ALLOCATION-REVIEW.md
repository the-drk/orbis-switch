# BOTW allocation review — diagnostic candidate, not a fix

## Scope and evidence

Tested run [46742587839](https://github.com/the-drk/orbis-switch/actions/runs/46742587839)
uses core `68e15e05f5c3bc19d20bd09fb2f32ce4fecc2e9c` and the experimental
larger caches on cores 1 and 2. Exact symbols were recovered and hash-verified
in [46950155603](https://github.com/the-drk/orbis-switch/actions/runs/46950155603).
Stack-scanned addresses suggest JIT emission; they are not a verified unwind.
No failed request size or crash-time heap snapshot is available.

The core's `externals/CMakeLists.txt` builds
`externals/ps4sup/dps4/ps4_runtime.cpp` and `ps4_dlmalloc.c` into `ps4sup`.
This is a modified copy, not the separate Dolphin vendor runtime or its
`toolchain/runtime/ps4_malloc.c`. Preserve their upstream licenses and credits.
The independent-fork authorization applies here only; no upstream submission.

## Findings from the pinned source

- The 512 MiB heap is mapped from **system flexible memory**. The boot's
  available-flexible query is separate; 383 MiB available does not mean a
  512 MiB heap reservation failed.
- dlmalloc uses fixed mapped heaps: `HAVE_MMAP`, `HAVE_MORECORE` and
  `HAVE_MREMAP` are disabled. A full main heap can trigger a one-time
  direct-memory overflow attempt (512/384/256/128 MiB). That pool also serves
  guest RAM and GPU allocations. Other threads do not wait for an in-progress
  overflow initialization; this is a possible failure window, not an observed
  cause in the supplied logs.
- The core already tracks approximate live usable bytes in the main and
  overflow heaps. These counters do not measure the largest free block or
  prove that a particular request can fit. Heap footprint alone is also not
  live allocation usage.
- Existing `reportFailure` logs request size but shares `g_errors`' eight-message
  allowance with other errors and then scans 512 stack words without checking
  the stack mapping. Missing failure lines are not proof of a particular cause.
- `A64EmitX64::EmitLeafTerminal` is `noexcept`. An allocation exception escaping
  it terminates the process, consistent with the symbolized terminate candidate.
  Removing `noexcept` is not a safe out-of-memory recovery strategy.
- Cache invalidation calls both code-buffer and emitter clearing. The A64
  emitter clears block ranges, fast dispatch and fastmem patch information;
  shared labels are cleared after emission. This inspection does not establish
  a bookkeeping leak or bound all retained container capacity.

## Related-port comparison (historical upstream work, not our test results)

| Repository / inspected revision | Relevant finding and applicability |
|---|---|
| `ps4-switch-emu/ps4-switch-emu` `1c6066e8685829df884ba6de0bce39c45a663bbb` | Current head matches the tested wrapper pin; no newer wrapper fix established. The core pin above contains heap counters and blocking allocator mutexes already. |
| `alechurri/nx-on-orbis` `11b2c656c441a3efc0e6b465fa2b8277ffb0e045` | Patches 0005/0008 use direct-memory JIT buffers and reduce cache/fiber memory. Heap census tracks allocations >=1 MiB. Different memory placement; not evidence our small JIT-label request failed. Do not move code buffers into scarce direct memory blindly. |
| `MrKitsune9/Orbis-EDEN` `f004df1c7a812cc65703d8f937d0bd12a6d06a58` | Tree contains byte-identical 0005/0008 patches and heap census. Same applicability limits; not a separate confirmed BOTW fix. |
| `xatyy/Eden4` `fab246cbac93c7995aaf451dca83ae93ba0bd234` | `runtime/port/ps4_runtime.cpp` bounds stack scans and adds serialized, incremental overflow heaps with a GPU reserve. Relevant follow-up if diagnostics identify overflow exhaustion/initialization. Changes allocation policy substantially; not transplanted into this candidate. |
| `cualquiercosa327/ProsperoEden` `b91984737a7482f2ba730334fb62ac389c6c8fa8` | `headless/jit-allocator.h` separates writable/executable views, releases mappings on bookkeeping exceptions and checks request rounding. Useful lifecycle principles, but a different PS5 memory/alias path, not a direct PS4 heap fix. |
| `niakw/ProsperoEden-Encore` `37580a2f7e7835c194ece5754e1404c721f49a4e` | Native code-capacity review documents overflow-safe subtraction checks instead of `size_ + alloc_size`. Worth a separate correctness change; not proof of this `bad_alloc`, and no PS5 ABI/SDK code is imported. |

## Prepared candidate and validation limits

`patches/pse/0003-allocation-failure-diagnostics.patch` targets only the pinned
core's failure-reporting function. It separates the allocation-failure allowance
from unrelated errors, uses a per-thread recursion guard, reports failed bytes,
caller, existing usage counters, regular-flexible query result and overflow
attempt state. It replaces the unsafe stack scan on this path with those fields.
It does not change heap sizes, fallback order, JIT caches or exception handling.
No new containers or heap-statistics locks are used in the reporter.

Patch application was checked against the exact downloaded source using
`git apply --check`; repository whitespace validation passed. An initial malformed
hunk count was corrected before that successful check. These are static checks,
not compilation or evidence the logging path works on PS4. The diagnostic patch
is **not enabled in any build workflow**. No local build, probe, console run or
new hosted run was launched during that initial static review.

Subsequent authorized hosted validation
[46982951563](https://github.com/the-drk/orbis-switch/actions/runs/46982951563)
passed: `scripts/test-pse-allocation-report.py` extracts and compiles the actual
patched function with host AddressSanitizer/UndefinedBehaviorSanitizer. The fixture
simulates memory queries and fixed-buffer logging, including recursive logging,
prior unrelated errors, reporting limits, overflow publication, query failure and
zero/maximum request sizes. This is isolated failure injection, not full allocator
or PS4 log-sink validation. No local build/probe or console run occurred. Full PS4
runtime compilation and log-sink behavior still need validation before a console
diagnostic package is offered; the patch remains disabled in emulator workflows.

## Subsequent full build and diagnostic package gate

The opt-in `allocation_diagnostics` workflow input defaults off. With it enabled,
full PS4-target build, link, conversion and import checks passed in run
46983432280. This supersedes the earlier full-compilation pending state above;
PS4 log-sink execution remains unverified. Cache-only packaging is requested in
run 47055890704. No allocation policy change has been made.

If a package passes inspection and the owner chooses to test it on the console:

1. Preserve the previous package and configuration. This candidate uses baseline
   caches, unlike the earlier larger-cache BOTW package; disclose that difference
   when interpreting outcomes. Do not combine it with unrelated setting changes.
2. Repeat the same menu/cutscene sequence and note whether it reaches the same
   point, crashes earlier/later, or avoids the crash. No outcome is guaranteed.
3. Keep console files private. Share only relevant diagnostic lines from
   `/data/switch-emu/logs/boot-trace.log` and the crash report, after reviewing
   for personal paths or other private content. Never commit/upload raw logs to CI.
4. Look for `[dolphin] heap:` lines with failed request bytes, caller ELF address,
   approximate main/overflow usage and regular-flexible query status. Absence of
   these lines does not prove sufficient memory or a working logger.
5. Resolve any new crash addresses against this candidate's original cached ELF,
   not the previous build's symbols. A non-crashing baseline run would still not
   isolate whether cache sizing caused the original failure.

This is a proposed owner-run procedure, not authorization to execute a console
test automatically, and not a claim that the crash is fixed.
