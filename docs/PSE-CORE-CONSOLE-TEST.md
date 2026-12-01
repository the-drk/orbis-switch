# First console test: ps4-switch-emu core on PS4 Pro (firmware 12.52, GoldHEN)

**Status: not performed; requires separate console-test approval.** Upstream reports testing firmware 13.02;
12.52 is unverified. Package creation passed hosted CI, but independent content inspection is pending.
Do this only when you accept
the usual risks of running homebrew on a jailbroken console (an app crash or a console restart is possible).
The package is built by `pse-core.yml` with `package: true` (see that file) and holds the emulator only:
no keys, firmware or games.

## Before you start
- Download the `pse-core-pkg` artifact from the Actions run (kept 1 day), unzip it, check the SHA-256 against
  `pse-pkg-manifest.txt` in `pse-core-provenance`. The file is `IV0000-SWEM00001_00-SWITCHEMU0000000.pkg`.
- Leave the PS4 Pro GPU experiment off: do not create `/data/switch-emu/gpu-pro.txt` for this first test.
- Check whether title ID `SWEM00001` or `/data/switch-emu` is already used by another installation.
  This target retains upstream identity/data paths; do not overwrite an existing installation or data.
- Do not add keys, firmware or games yet. First test launcher startup only. A later homebrew test
  must use a specifically selected public-source diagnostic with recorded license, revision and hash;
  not every NRO is independent of firmware/services.

## Steps
1. Copy the `.pkg` to the PS4 (for example `/data/pkg/`, over GoldHEN's FTP) and install it with GoldHEN's Package Installer.
2. Start **PS4 Switch Emu** from the home screen. The first start creates `/data/switch-emu/`.
3. Check **Settings -> About** (shows the app version and your PS4 firmware) and **Settings -> Setup**.
4. Stop after launcher checks. Homebrew execution is a separately approved test with a selected diagnostic.
5. Close the app. Copy `/data/switch-emu/logs/` back to your computer.

## What to record locally
- Which step was the last one that worked, and what you saw at the first failure (black screen, error code, reboot).
- `boot-trace.log` (how far startup got, frame-rate lines), `emulator.log`, and `crash.log` if it exists.
- `radv-ps4.log`, `gpu-fault.txt`, `gpu-hang.txt` if they exist.
- The About screen's version and firmware lines.
Keep all raw runtime logs, captures, keys, firmware and game files local; do not upload them to GitHub or CI.
Share only a reviewed, sanitized summary (last successful step, error code, build hash and firmware).
Record that summary in `docs/BUILD-RESULTS.md` as "console, 12.52" so it
stays separate from hosted-CI results and from upstream's 13.02 report.

## Reading the result
- Installs but crashes at launch: investigate loader/import availability, runtime initialization, memory and
  graphics using local diagnostics. Static import consistency already passed; it does not prove exports exist.
- Launcher appears: startup paths worked for that build/firmware. This does not validate the whole runtime,
  JIT, guest rendering, audio, stability or games. Next: a separately approved public homebrew diagnostic.
