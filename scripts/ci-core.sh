#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
# The SDK resolves unversioned clang/llvm-ar/llvm-ranlib names. Ubuntu installs
# LLVM 18's matching aliases here, not necessarily on the runner's default PATH.
export PATH="/usr/lib/llvm-18/bin:$PATH"
for tool in clang clang++ llvm-ar llvm-ranlib ld.lld ninja; do
  command -v "$tool"
done
mkdir -p ci-results
bash scripts/fetch-eden.sh
{
  echo "project_commit=$(git rev-parse HEAD)"
  echo 'eden_base=5f142c7926d0c7fcbbd0ce30794d72f638a43b2a'
  sha256sum deps/eden-5f142c79.tar.gz patches/eden/*.patch
} > ci-results/core-inputs-manifest.txt
bash configure-eden.sh
# Fail early if LZ4 falls back to a system package instead of the PS4 target.
cmake --build build-eden --target lz4_static --parallel 2
find build-eden -type f -name liblz4.a -print > ci-results/lz4-output-paths.txt
test -s ci-results/lz4-output-paths.txt
{
  echo 'lz4_source=lz4/lz4@ebb370ca83 (checksum pinned by Eden cpmfile.json)'
  while IFS= read -r archive; do
    test -s "$archive"
    sha256sum "$archive"
    llvm-ar t "$archive"
  done < ci-results/lz4-output-paths.txt
} > ci-results/lz4-output-manifest.txt
cmake --build build-eden --target eden-ps4 --parallel 2
find build-eden -type f -name eden-ps4 -print > ci-results/core-output-paths.txt
test -s ci-results/core-output-paths.txt
while IFS= read -r elf; do
  file "$elf"
  llvm-readelf-18 -h "$elf"
  sha256sum "$elf"
done < ci-results/core-output-paths.txt > ci-results/core-output-manifest.txt
