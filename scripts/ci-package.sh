#!/usr/bin/env bash
# Build only in the disposable hosted workspace; never upload the binary PKG.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
mkdir -p ci-results
exec > >(tee ci-results/package-tool-manifest.txt) 2>&1
echo 'scope=hosted candidate packaging; no installation or console execution'
sdk="$ROOT/sdk-dl/orbis-sdk-v1/sdk"
if [[ ! -f "$sdk/bin/linux/PkgTool.Core" ]]; then
  # Cache contains outputs, not SDK executables. Re-fetch the same verified SDK
  # when packaging a cache hit. No floating host-library downloads.
  archive="$RUNNER_TEMP/orbis-package-sdk.tar.gz"
  curl --fail --location --retry 3 --proto '=https' --tlsv1.2 \
    https://github.com/orbis-ports/orbis-porting-kit/releases/download/orbis-sdk-v1/orbis-sdk-v1.tar.gz \
    -o "$archive"
  echo "f4f079a4df334b46a76996f895283904283d6a006f97102aafaa53d4ecfc9622  $archive" | sha256sum --check
  tar --no-same-owner -xzf "$archive" -C sdk-dl
fi
tool="$sdk/bin/linux/PkgTool.Core"
test -x "$tool"
sha256sum "$tool"
export DOTNET_SYSTEM_GLOBALIZATION_INVARIANT=1
ulimit -c 0
cd build-eden/package-stage
# The explicit GP4 lists only generated EBOOT, metadata and original icon.
"$tool" pkg_build package.gp4 .
pkg='IV0000-ORSW00001_00-ORBISSWITCH000000.pkg'
test -s "$pkg"
python3 - "$pkg" <<'PY'
from pathlib import Path
import hashlib
import sys
p = Path(sys.argv[1])
data = p.read_bytes()
if data[:4] != b'\x7fCNT':
    raise SystemExit('Unexpected PKG magic')
print(f'candidate={p.name} size={len(data)} sha256={hashlib.sha256(data).hexdigest()}')
print('PASS=PkgTool returned success, nonempty PKG with expected magic')
print('NOT_VALIDATED=independent package file-table inspection, installability, console execution')
print('PUBLICATION=disabled; candidate remains in disposable runner workspace')
PY
