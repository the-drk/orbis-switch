#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
export CMAKE_BUILD_PARALLEL_LEVEL=2
mkdir -p sdk-dl deps ci-results
archive="$ROOT/sdk-dl/orbis-sdk-v1.tar.gz"
curl --fail --location --retry 3 --proto '=https' --tlsv1.2 \
  https://github.com/orbis-ports/orbis-porting-kit/releases/download/orbis-sdk-v1/orbis-sdk-v1.tar.gz \
  -o "$archive"
# Release asset 572744939; matches GitHub's SHA-256 digest and the publisher's
# orbis-sdk-v1.tar.gz.sha256. This is not the repacked GTA4 CI SDK bundle.
echo "f4f079a4df334b46a76996f895283904283d6a006f97102aafaa53d4ecfc9622  $archive" | sha256sum --check
tar --no-same-owner -xzf "$archive" -C sdk-dl
test -f sdk-dl/orbis-sdk-v1/sdk/lib/crt1.o
test -f sdk-dl/orbis-sdk-v1/orbis-compat/cmake/orbis-tls.ld

# Exact upstream release commit, not a moving branch or cache-dependent checkout.
git init -q deps/llvm-project
git -C deps/llvm-project remote add origin https://github.com/llvm/llvm-project.git
git -C deps/llvm-project sparse-checkout init --cone
git -C deps/llvm-project sparse-checkout set runtimes libcxx libcxxabi libunwind cmake llvm/cmake third-party
git -C deps/llvm-project fetch --depth 1 --filter=blob:none origin 3b5b5c1ec4a3095ab096dd780e84d7ab81f3d7ff
git -C deps/llvm-project checkout --detach FETCH_HEAD
python3 - <<'PY'
from pathlib import Path
p = Path('deps/llvm-project/libcxx/src/filesystem/operations.cpp')
s = p.read_text()
old = '#if __has_include(<sys/sendfile.h>)'
assert s.count(old) == 1, 'LLVM sendfile guard changed'
p.write_text(s.replace(old, old + ' && !defined(__ORBIS__)', 1))
PY
cmake -S deps/llvm-project/runtimes -B build-libcxx -G Ninja \
  -DCMAKE_TOOLCHAIN_FILE="$ROOT/toolchain/runtimes-ps4.cmake" -DCMAKE_BUILD_TYPE=Release \
  -DLLVM_ENABLE_RUNTIMES='libcxx;libcxxabi' \
  -DLIBCXX_ENABLE_SHARED=OFF -DLIBCXXABI_ENABLE_SHARED=OFF \
  -DLIBCXX_HAS_MUSL_LIBC=ON -DLIBCXX_CXX_ABI=libcxxabi \
  -DLIBCXX_ENABLE_THREADS=ON -DLIBCXX_HAS_PTHREAD_API=ON \
  -DLIBCXXABI_ENABLE_THREADS=ON -DLIBCXXABI_HAS_PTHREAD_API=ON \
  -DLIBCXX_ENABLE_NEW_DELETE_DEFINITIONS=OFF -DLIBCXXABI_USE_LLVM_UNWINDER=OFF \
  -DLIBCXX_ENABLE_TIME_ZONE_DATABASE=OFF -DLIBCXX_INCLUDE_BENCHMARKS=OFF \
  -DLLVM_INCLUDE_TESTS=OFF -DLIBCXX_INCLUDE_TESTS=OFF -DLIBCXXABI_INCLUDE_TESTS=OFF \
  -DCMAKE_INSTALL_PREFIX="$ROOT/libcxx18"
cmake --build build-libcxx --target install --parallel 2
echo '#undef __FreeBSD__' >> libcxx18/include/c++/v1/__config_site
{
  echo "project_commit=$(git rev-parse HEAD)"
  echo "llvm_commit=$(git -C deps/llvm-project rev-parse HEAD)"
  sha256sum "$archive" libcxx18/lib/libc++.a libcxx18/lib/libc++abi.a
  clang-18 --version
  cmake --version
} > ci-results/bootstrap-manifest.txt
