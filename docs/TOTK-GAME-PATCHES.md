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
| 1.4.3 | [Dynamic 60 FPS experimental kit](https://github.com/flabanabba8/totk-60fps-1.4.3) | Exact build ID `277178B7DBA1B6D4949A84778D4ABC58B31B34F5`; tested only on Linux x86-64 with a repaired Ryujinx and RTX 4090. Not a PS4 Pro-ready patch. Do not enable it on this target. |

Older community collections warn that some Dynamic FPS variants are incompatible with one another and that game physics can break when performance falls below roughly 15 FPS. A dynamic-timestep patch preserves simulation timing; it does not create CPU headroom or raise the emulator's actual FPS.

## PS4 Pro tuning policy

1. Keep the game's native 30 FPS target as the first objective.
2. Do not force a 60 FPS cap on the Jaguar CPU.
3. Use one dynamic timing implementation only. Never combine Dynamic FPS with DynamicFPS++ or a static FPS patch unless that specific package explicitly requires the combination.
4. Keep resolution, LOD, shadows and other visual mods separate from timing patches so regressions can be isolated.
5. Back up the save before testing. Disable the patch folder to roll back.

## What is not bundled

Orbis Switch does not bundle game executables, keys, firmware, save data, or generated game-specific NSO patches. The user supplies a legally obtained patch file for their own game build. No game-specific patch has been activated by default.

## Next integration gate

Before selecting or adapting a game-specific patch, record the user's TOTK update version and the exact `main` NSO Build ID from the emulator log. Then verify the patch's version/build ID and test it on the same scene with a fixed save, resolution and Pro mode. Record actual FPS, frame-time percentiles, game-speed/physics behavior and crashes. The first candidate should be a 30 FPS dynamic-timing patch, not a 60 FPS patch.
