# First console test: ps4-switch-emu core on PS4 Pro (firmware 12.52, GoldHEN)

**Status: not performed.** Upstream tested only firmware 13.02; 12.52 is unverified. Do this only when you accept
the usual risks of running homebrew on a jailbroken console (an app crash or a console restart is possible).
The package is built by `pse-core.yml` with `package: true` (see that file) and holds the emulator only:
no keys, firmware or games.

## Before you start
- Download the `pse-core-pkg` artifact from the Actions run (kept 1 day), unzip it, check the SHA-256 against
  `pse-pkg-manifest.txt` in `pse-core-provenance`. The file is `IV0000-SWEM00001_00-SWITCHEMU0000000.pkg`.
- Leave the PS4 Pro GPU experiment off: do not create `/data/switch-emu/gpu-pro.txt` for this first test.
- Do not add keys, firmware or games yet; homebrew `.nro` files run without them.

## Steps
1. Copy the `.pkg` to the PS4 (for example `/data/pkg/`, over GoldHEN's FTP) and install it with GoldHEN's Package Installer.
2. Start **PS4 Switch Emu** from the home screen. The first start creates `/data/switch-emu/`.
3. Check **Settings -> About** (shows the app version and your PS4 firmware) and **Settings -> Setup**.
4. Optional: put any Switch homebrew `.nro` you have into `/data/switch-emu/games/` and launch it.
5. Close the app. Copy `/data/switch-emu/logs/` back to your computer.

## What to send back (text only)
- Which step was the last one that worked, and what you saw at the first failure (black screen, error code, reboot).
- `boot-trace.log` (how far startup got, frame-rate lines), `emulator.log`, and `crash.log` if it exists.
- `radv-ps4.log`, `gpu-fault.txt`, `gpu-hang.txt` if they exist.
- The About screen's version and firmware lines.
Do not send keys, firmware or game files. Record the result in `docs/BUILD-RESULTS.md` as "console, 12.52" so it
stays separate from hosted-CI results and from upstream's 13.02 report.

## Reading the result
- Installs but crashes at launch: the likely suspects are firmware differences (12.52 vs 13.02) or the unconverted
  imports; the logs say which. This is useful data, not a failure of the project.
- Launcher appears: the OELF/EBOOT and runtime are fine on your firmware. Next: homebrew tests, then games.
