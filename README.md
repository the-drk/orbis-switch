# Orbis Switch

An independent, experimental PS4 Pro Switch-emulation integration project based
on nx-on-orbis, with selected reference tools from Eden4, PS4 Switch Emu and
Orbis-EDEN. GPL-3.0-or-later; component licenses and credits are preserved.

**Development baseline only. No build or console test of this repository has
been completed. No performance improvement or commercial-game compatibility is
claimed. There is no downloadable release yet.**

## What is actually included

- Active starting source: nx-on-orbis frontend, platform glue, 27 Eden patches,
  tests and toolchain scripts, pinned to `11b2c656`.
- Eden4: standalone AArch64 JIT harness and guest torture-test source, staged
  under `reference/eden4/`. Not wired into this older core yet.
- PS4 Switch Emu: homebrew audio, graphics, GPU, controller, CPU and fastmem test
  source under `reference/ps4-switch-emu/`. Not built or validated here yet.
- Orbis-EDEN: Linux CI adaptation scripts under `reference/orbis-eden/`.
  These are reference scripts, not a ready-to-run workflow for this repository.

**These components are selected for evaluation, not a tested merged emulator.**
See [integration status](docs/INTEGRATION.md) and the
[repository audit](docs/REPOSITORY-AUDIT.md). Original nx documentation is
preserved in [docs/NX-ON-ORBIS-README.md](docs/NX-ON-ORBIS-README.md).

## Initial milestones

1. Adapt and pin a hosted Linux build, including SDK/dependency hashes.
2. Validate ELF/EBOOT/package identity and retain matching debug symbols.
3. Run homebrew CPU, known-color presentation, input and generated-audio tests.
4. Establish a repeatable 15-minute stable homebrew baseline on PS4 Pro.
5. Test a privately owned light game; optimize only measured bottlenecks.

Enhanced Pro GPU mode and experimental fastmem are not accepted defaults.
Existing scripts still contain original-machine paths. Do not run the reference
CI scripts blindly or interpret upstream performance as this project's results.

## Assets and upstream boundaries

No keys, firmware, commercial games, SDK binaries, Sony system modules or built
homebrew binaries are included. Keep privately dumped files and raw runtime logs
local. A manually dispatched public bootstrap workflow checks the imported host
ownership fixture and cross-builds the LLVM runtime with a verified public SDK.
Only text provenance is uploaded; this workflow does not build an emulator PKG.

This is AI-assisted independent work, not endorsed by Eden, Nintendo, Sony or
the four source projects. Do not submit its AI-generated changes to upstream
projects that prohibit them. No Eden4 embedded core or PS4 Switch Emu core is
vendored here; review their workspace policies before any future integration.

## Credits and license

Alejo / alechurri (nx-on-orbis), xatyy (Eden4), ps4-switch-emu contributors,
MrKitsune9 (Orbis-EDEN), Eden/yuzu, Dynarmic, ProsperoEden, DolphinPS4,
OpenOrbis, orbis-ports, Mesa, LLVM, switchbrew and other component authors.
See [NOTICE.md](NOTICE.md), [LICENSE](LICENSE), component licenses and
[source provenance](docs/SOURCES.json).
