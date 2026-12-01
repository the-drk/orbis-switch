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
