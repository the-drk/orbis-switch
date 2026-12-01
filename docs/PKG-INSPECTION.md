# Independent candidate PKG inspection

`pkg-inspect.yml` reuses the existing public-source candidate from run 46591642986.
It never compiles, packages, executes the emulator, or republishes the binary.
The source repository/commit/run conclusion and the previously recorded package
SHA-256 are fixed; an expired artifact fails rather than triggering a rebuild.

`scripts/inspect-pkg.py` is an independent read-only parser of the CNT envelope
and public metadata, using the public format definitions in maxton/LibOrbisPkg:
`LibOrbisPkg/PKG/PkgReader.cs` (header offsets), `Entry.cs` (32-byte metadata
records), and `Enums.cs` (PARAM_SFO/ICON0 identifiers). No implementation code,
keys, cryptography or SDK binaries are copied. Reference:
https://github.com/maxton/LibOrbisPkg/tree/master/LibOrbisPkg/PKG

Checks: full-file hash and declared size, application/content identity, bounded
entry table and body/PFS regions, unique entry IDs, SFO field bounds/identity,
plain development attributes, and 512x512 icon PNG header.

**Not a complete content audit:** the PFS filesystem (which contains EBOOT and
other runtime files) is not enumerated or decrypted. Metadata entries are not a
runtime file inventory. This cannot establish EBOOT equality, absence of extra
payload files, installability, signature validity, complete PNG integrity or
console compatibility. Full payload inspection remains a separate gate.

Hosted validation passed in [run 46600338662](https://github.com/the-drk/orbis-switch/actions/runs/46600338662)
(commit c33467f), taking 20s without rebuilding. The expected 62,259,200-byte
package hash matched; 14 metadata entries, title ID SWEM00001, APP_VER 00.01,
ATTRIBUTE 0 and the 512x512 icon header passed. The limitations above remain.
No local probe or console run is authorized by this workflow.

## Inner payload parser (hosted validation passed)

`inspect-pkg-payload.py` is restricted to this exact public candidate SHA-256.
It uses only the builder's public all-zero development passcode, not console or
commercial-content keys. AES-XTS uses Ubuntu's packaged Python cryptography.
Decrypted bytes remain in memory; no executable is launched or extracted to disk.

Independent format parsing follows public definitions at LibOrbisPkg commit
`643477263b2644e0803e0f58b8726ea4e3f3b7d4`: PfsStructs.cs, PfsProperties.cs,
PfsReader.cs, PFSCReader.cs, XtsDecryptReader.cs and Util/Crypto.cs. No upstream
implementation is vendored. Unsupported layouts and bounds failures stop inspection.

The initial allowlist failed in run 46601068769: SFO/icon are outer metadata,
not inner files; upstream also includes two small OpenOrbis sample modules.
The corrected allowlist is EBOOT, version.txt, builder-added keystone and exactly
libc.prx/libSceFios2.prx, requiring byte equality with pinned public OpenOrbis
samples and fixed hashes. Revalidation passed in run 46601941661 (fb773c5):
all five inner files matched the allowlist, both modules matched public sample
bytes, and EBOOT matched its same-run conversion hash. Source/license details are in
UPSTREAM-FIXES.md. No arbitrary console modules are accepted.
EBOOT must match `f4759880...09330e`, from the **same source run's**
conversion manifest, not a different target or rebuild. A package-script second
conversion may differ; such a mismatch must be investigated rather than accepted.
This adds no signature-authenticity, firmware-export, installation or runtime proof.
