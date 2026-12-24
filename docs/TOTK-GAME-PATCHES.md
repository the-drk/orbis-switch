# TOTK game-patch support on PS4 Pro

## Existing loader support

The pinned Eden core already has a game-mod pipeline; this does not need a new patch-loader implementation:

- `PatchManager::CollectPatches` scans each mod's `exefs/` directory for `.ips` and `.pchtxt` files.
- `PatchManager::PatchNSO` applies only patches whose NSO Build ID matches the running module.
- `PatchManager::PatchExeFS` also layers `exefs/` directories.
- On OpenOrbis, `EdenPath::LoadDir` is rooted at `/data/switch-emu`, so the load directory is `/data/switch-emu/load`.

Relevant pinned source:
- [patch_manager.cpp](https://github.com/ps4-switch-emu/ps4-switch-emu-core/blob/68e15e05f5c3bc19d20bd09fb2f32ce4fecc2e9c/src/core/file_sys/patch_manager.cpp)
- [filesystem.cpp](https://github.com/ps4-switch-emu/ps4-switch-emu-core/blob/68e15e05f5c3bc19d20bd09fb2f32ce4fecc2e9c/src/core/hle/service/filesystem/filesystem.cpp)
- [path_util.cpp](https://github.com/ps4-switch-emu/ps4-switch-emu-core/blob/68e15e05f5c3bc19d20bd09fb2f32ce4fecc2e9c/src/common/fs/path_util.cpp)

## Folder layout

TOTK title ID: `0100F2C0115B6000`.

Place a user-supplied, version-matched patch file here:

```text
/data/switch-emu/load/0100F2C0115B6000/
  TOTK-Dynamic30/
    exefs/
      <MAIN_BUILD_ID>.pchtxt
```

An IPS patch is also accepted:

```text
/data/switch-emu/load/0100F2C0115B6000/TOTK-Dynamic30/exefs/<MAIN_BUILD_ID>.ips
```

The patch filename/build ID must match the `main` NSO build ID logged by the emulator. The core logs a line from `PatchManager::HasNSOPatch` when checking patch existence. Do not use a build ID from `sdk`, `rtld` or a subsdk; use `main`.

## Public TOTK patch compatibility notes

| Game update | Public patch reference | Current assessment for PS4 Pro |
|---|---|---|
| 1.2.1 | [Max DFPS++ / NX Optimizer](https://github.com/MaxLastBreath/nx-optimizer) | Public project lists 1.2.1 support and a 20/30/60 cap model. A 30 FPS cap is the only sensible first test on Jaguar; not yet validated on Orbis Switch. |
| 1.4.2 | [NX Optimizer supported-version list](https://github.com/MaxLastBreath/nx-optimizer) | Version listed as supported, but the exact patch package and PS4 behavior still need checking. |
| 1.4.3 | [Dynamic 60 FPS v0.2.0 kit](https://github.com/flabanabba8/totk-60fps-1.4.3) | Exact `main` Build ID `277178B7DBA1B6D4949A84778D4ABC58B31B34F5`; input SHA-256 `1ff28d5d262419897f728f84e1954cefff95b14af645235e905d19f915ecf7d4`. It generates a private full `exefs/main` override, not an IPS/.pchtxt. Tested only on Linux x86-64 with repaired Ryujinx 1.3.3 + RTX 4090. Not validated on PS4 Pro; do not enable yet. |

Older community collections warn that some Dynamic FPS variants are incompatible with one another and that game physics can break when performance falls below roughly 15 FPS. A dynamic-timestep patch preserves simulation timing; it does not create CPU headroom or raise the emulator's actual FPS.


## 1.4.3 exact-build research

The current public 1.4.3 dynamic-timing kit identifies the target precisely:

- Title ID: `0100F2C0115B6000`
- `main` NSO Build ID: `277178B7DBA1B6D4949A84778D4ABC58B31B34F5`
- Expected unmodified decompressed `main` size: 60,972,640 bytes
- Expected unmodified `main` SHA-256: `1ff28d5d262419897f728f84e1954cefff95b14af645235e905d19f915ecf7d4`
- Public generator: [build_dynamic.py](https://github.com/flabanabba8/totk-60fps-1.4.3/blob/main/dynamic/build_dynamic.py)
- Hook source: [timing.s](https://github.com/flabanabba8/totk-60fps-1.4.3/blob/main/dynamic/timing.s)
- Compatibility and limitations: [dynamic README](https://github.com/flabanabba8/totk-60fps-1.4.3/blob/main/dynamic/README.md)

This kit does **not** produce an IPS or `.pchtxt`; it writes a complete modified NSO `main` after checking the exact input hash, Build ID, segment layout and patch-site instructions. The existing pinned Eden `PatchExeFS` code layers `exefs/` directories, so a complete `exefs/main` override is structurally supported by the loader. That does not prove the generated binary is compatible with Orbis Switch's guest CPU/JIT, timer emulation, memory mapping, cache coherency or PS4 runtime.

The public timing hook reads the guest ARM generic timer (`cntpct_el0` / `cntfrq_el0`), converts elapsed host-observed frame time to a game timestep, clamps the timestep to 1/240–1/20 second and patches four cap-related instructions. The upstream smoke test was on Linux x86-64 with a locally repaired Ryujinx 1.3.3 and RTX 4090. It explicitly reports that sustained performance below 20 FPS can slow gameplay, and that physics, cutscenes, shrines, Ultrahand and long-session stability remain unverified. This is a poor default for Jaguar if the emulator cannot sustain the target.

A second 1.4.3 implementation, [AurelioB/totk-android](https://github.com/AurelioB/totk-android/blob/cf3053379d021fdb4f48402de8576cf42d1b665a/games/totk/runtime/game_patches_v143.c), uses per-site SHA-256 guards and a runtime-specific host integration. It is useful as research for safe patch-site validation, but it is not a drop-in IPS/.pchtxt patch and its Android runtime hooks must not be transplanted into Orbis Switch unchanged.

### PS4 Pro decision

Do not apply the 60 FPS kit or the Android runtime patch to the PS4 Pro build yet. First preserve the native 30 FPS game timing and improve emulator throughput (ASTC decode/memory pressure, CPU/JIT hot paths, synchronization and shader compilation). A 30 FPS patch must be separately derived from 1.4.3's verified instructions and tested against a fixed save/scene; changing only a cap constant is not sufficient evidence that simulation timing and physics remain correct.

## PS4 Pro tuning policy

1. Keep the game's native 30 FPS target as the first objective.
2. Do not force a 60 FPS cap on the Jaguar CPU.
3. Use one dynamic timing implementation only. Never combine Dynamic FPS with DynamicFPS++ or a static FPS patch unless that specific package explicitly requires the combination.
4. Keep resolution, LOD, shadows and other visual mods separate from timing patches so regressions can be isolated.
5. Back up the save before testing. Disable the patch folder to roll back.

## 30 FPS timing tool for 1.4.3

[`tools/totk/`](../tools/totk/README.md) now builds a private `exefs/main` from the user's own dump,
keeping the 30 FPS cap. It is untested with the game.

## What is not bundled

Orbis Switch does not bundle game executables, keys, firmware, save data, or generated game-specific NSO patches. The user supplies a legally obtained patch file for their own game build. No game-specific patch has been activated by default.

## Next integration gate

Before selecting or adapting a game-specific patch, record the user's TOTK update version and the exact `main` NSO Build ID from the emulator log. Then verify the patch's version/build ID and test it on the same scene with a fixed save, resolution and Pro mode. Record actual FPS, frame-time percentiles, game-speed/physics behavior and crashes. The first candidate should be a 30 FPS dynamic-timing patch, not a 60 FPS patch.
