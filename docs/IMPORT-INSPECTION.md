# Orbis import inspection

`scripts/inspect-orbis-imports.py` is an independent static decoder based on
the public format definitions and conversion algorithm in OpenOrbis/create-fself:

- `pkg/oelf/PS4Constants.go`: SCE segment/dynamic tag identifiers.
- `pkg/oelf/OELFGenDynlibData.go`: table offsets relative to PT_SCE_DYNLIBDATA,
  packed library/module IDs, NID hashing and index encoding.
- https://github.com/OpenOrbis/create-fself

No converter code is vendored or changed. The decoder uses only the generated
ELF/OELF, not proprietary console export lists. It bounds-checks tables, reads
NEEDED names from the SCE string table rather than stale ELF section metadata,
checks library/module references, and compares converted NIDs against original
undefined dynamic symbols. A mismatch fails inspection; it does not automatically
justify changing the converter or dropping imports.

This does not establish that a particular console firmware exports each NID.
It also does not validate relocation execution or GPU/runtime correctness.
Hosted validation passed in run 46513717737 (4c14403): all 187 original undefined
dynamic symbols match the converted NIDs and valid library/module identities.
All nine NEEDED entries decode as expected PS4 module names using the SCE string
table. Generic LLVM's earlier odd names are not the SCE-table dependency names.
