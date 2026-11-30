#!/usr/bin/env bash
# Static inspection only: never execute the target or stage private assets.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
mkdir -p ci-results
elf=build-eden/bin/eden-ps4
test -s "$elf"
{
  echo 'scope=static ELF inspection; not console-loader validation'
  llvm-readelf-18 --file-header --program-headers --dynamic --wide "$elf"
  echo '=== Undefined dynamic symbols (expected SDK imports may remain) ==='
  llvm-nm-18 --dynamic --undefined-only "$elf"
} > ci-results/core-loader-manifest.txt

# Converted Orbis ELF is distinct from the intermediate linker output.
llvm-readelf-18 --file-header --program-headers --dynamic --wide \
  build-eden/bin/eden-ps4.oelf > ci-results/converted-loader-manifest.txt
python3 scripts/inspect-orbis-imports.py > ci-results/orbis-imports-manifest.txt
python3 scripts/stage-package.py > ci-results/package-stage-manifest.txt

# Record the exact pinned bundle's conversion/packaging implementation, not
# assumptions based on the porting kit's moving default branch.
{
  for source in sdk-dl/orbis-sdk-v1/orbis-compat/cmake/ps4-openorbis.cmake \
                sdk-dl/orbis-sdk-v1/orbis-compat/cmake/ps4-package.cmake; do
    test -s "$source"
    sha256sum "$source"
    cat "$source"
  done
} > ci-results/sdk-packaging-manifest.txt

python3 - <<'PY' > ci-results/eboot-staging-manifest.txt
from pathlib import Path
import hashlib
import struct

print('scope=EBOOT presence/magic and minimal staging; not full SELF/PKG validation')
outputs = [Path('build-eden/bin/eden-ps4.oelf'), Path('build-eden/bin/eboot.bin')]
for path in outputs:
    if not path.is_file() or path.stat().st_size == 0:
        raise SystemExit(f'Missing or empty SDK conversion output: {path}')
    data = path.read_bytes()
    print(f'{path} size={len(data)} sha256={hashlib.sha256(data).hexdigest()} magic={data[:16].hex()}')
    if path.suffix == '.oelf' and data[:4] != b'\x7fELF':
        raise SystemExit('SDK OELF output does not have ELF magic')
    if path.name == 'eboot.bin':
        if len(data) < 32 or struct.unpack_from('<I', data)[0] != 0x1D3D154F:
            raise SystemExit('EBOOT lacks expected Orbis SELF magic/minimum header')
        stage = Path('build-eden/inspection-stage')
        # New dedicated directory: do not reuse or clean any existing package stage.
        stage.mkdir(exist_ok=False)
        (stage / 'eboot.bin').write_bytes(data)
        print('minimal_stage=inspection-stage/eboot.bin (hash-identical copy)')
print('NOT_STAGED=param.sfo, icon, modules, ROMFS, keys, firmware, games')
print('PACKAGE_STATUS=not built; metadata and runtime asset requirements still need review')
PY

python3 - <<'PY' > ci-results/self-structure-manifest.txt
from pathlib import Path
import struct

# Layout reference: OpenOrbis/create-fself pkg/fself/Structures.go and FSELF.go.
# This checks bounds and embedded ELF headers, not signatures or console imports.
data = Path('build-eden/bin/eboot.bin').read_bytes()
oelf = Path('build-eden/bin/eden-ps4.oelf').read_bytes()
magic, version, mode, endian, attr, key, header, meta, size, count, flags = struct.unpack_from('<I4BIHHQHH', data)
assert magic == 0x1D3D154F and endian == 1, 'Unsupported SELF header'
assert 0 < count <= 128, 'Invalid SELF entry count'
assert 32 + count * 32 <= header and header + meta <= len(data), 'SELF header bounds'
# Some fself writers declare final alignment without emitting trailing padding.
assert len(data) <= size <= (len(data) + 15) // 16 * 16, 'SELF declared size mismatch'
print(f'header_size={header} metadata_size={meta} declared_size={size} actual_size={len(data)} entries={count} flags={flags:#x}')
ranges = []
for i in range(count):
    properties, offset, length, memory = struct.unpack_from('<4Q', data, 32 + i * 32)
    assert offset >= header + meta and offset + length <= len(data), f'Entry {i} out of bounds'
    if length:
        ranges.append((offset, offset + length))
    print(f'entry={i} properties={properties:#x} offset={offset} size={length} memory={memory}')
for left, right in zip(sorted(ranges), sorted(ranges)[1:]):
    assert left[1] <= right[0], 'Overlapping SELF entries'
elf_offset = 32 + count * 32
assert data[elf_offset:elf_offset + 64] == oelf[:64], 'Embedded ELF header mismatch'
assert oelf[:6] == b'\x7fELF\x02\x01', 'Expected ELF64 little endian'
phoff = struct.unpack_from('<Q', oelf, 32)[0]
phsize, phcount = struct.unpack_from('<HH', oelf, 54)
assert phsize == 56 and 0 < phcount <= 128, 'Unexpected program-header layout'
length = phsize * phcount
assert phoff + length <= len(oelf), 'OELF program-header bounds'
assert data[elf_offset + 64:elf_offset + 64 + length] == oelf[phoff:phoff + length], 'Embedded program-header mismatch'
print(f'embedded_oelf_headers=match program_headers={phcount}')
print('PASS=basic container bounds, nonoverlapping entries, embedded OELF headers')
print('NOT_VALIDATED=cryptographic signatures, per-symbol console resolution, console loading')
PY
