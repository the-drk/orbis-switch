# Integration status

## Active baseline

nx-on-orbis source is imported without its Git history or bundled hbmenu.nro.
Its upstream README and notices remain available. Original upstream status and
release links refer to upstream artifacts, not a release from this repository.
The inherited build requires path adaptation before use on our hosted Linux CI.

## Reference imports, not active code

| Import | Why selected | Gate before activation |
|---|---|---|
| Eden4 tools/jit-harness | Actual Dynarmic correctness testing, A64 torture workloads | Adapt core APIs and absolute build paths; run correctness matrix; separate A32 coverage |
| PS4 Switch Emu homebrew tests | Focused audio, presentation, pad, CPU and GPU diagnostics | Review dependencies/licenses and build original homebrew; do not require private game assets |
| Orbis-EDEN ci scripts | Existing Linux adaptation of nx's Windows-oriented build | Pin downloads; remove cache-dependent assumptions; validate staged package contents |

Reference scripts may contain destructive cleanup, machine-specific paths and
unbounded parallelism. They must be adapted and reviewed before execution.
No workflow imports them automatically.

GPU sample binary ROMFS assets (teapot meshes and BC1 texture) were intentionally
omitted pending provenance review. Examples using them need locally regenerated
or separately reviewed assets before building; source import is not a build pass.

Do not import experimental texture-format hacks, skip additional shader stages,
or enable enhanced Pro mode merely to produce a package. Do not remove upstream
policy files to bypass workspace instructions. A core integration requires an
explicit policy review, license compliance and correctness tests.

## Validation at initial push

- Source provenance and component licenses recorded.
- Bundled homebrew executable omitted; retain its upstream license notice.
- No emulator compile, JIT execution, package generation or hardware validation.
- No CI workflow launched by this initial push.
