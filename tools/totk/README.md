# TOTK 1.4.3 30 FPS timing patch (PS4 Pro)

**Experimental. Tested only by running the hook in an ARM64 CPU simulator on hosted CI. Never run
with the game.**

It does **not** raise the frame rate. Omni-Station, a related PS4 port, reports TOTK at about
8-10 fps. This patch targets the slow motion that comes with low frame rates, by passing the game
the real time each frame took. The 30 FPS cap is unchanged.

`--full-speed-down-to` sets the lowest frame rate that still plays at full speed: 20, 15 (default),
12 or 10. Below it the game slows down again. Longer steps can break physics (falling through
floors, odd Ultrahand or cutscene behaviour). The source project only tested the 20 setting, with a
60 FPS cap on a PC. Back up your save first.

## Make the file (on a PC, from your own dump)

You need the unmodified, decompressed `main` from update 1.4.3 (60,972,640 bytes; the script
checks its SHA-256 and Build ID and refuses anything else).

```sh
pip install keystone-engine==0.9.2
python3 build_timing_main.py /path/to/main ./main-patched
```

Copy the output to the PS4, renamed to `main`:

```text
/data/switch-emu/load/0100F2C0115B6000/totk-30fps-timing/exefs/main
```

To undo, delete the `totk-30fps-timing` folder. Do not combine it with another FPS or timing mod.
**Never upload or share the generated file: it is Nintendo's code.**

## Source

Hook and builder adapted from
[flabanabba8/totk-60fps-1.4.3](https://github.com/flabanabba8/totk-60fps-1.4.3) at `13a704c`,
MIT license (`LICENSE` in this folder). Changes: no 60 FPS cap edits, 30 FPS fallback step,
selectable longest step.
