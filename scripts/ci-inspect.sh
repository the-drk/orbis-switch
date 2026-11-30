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
