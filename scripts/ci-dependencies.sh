#!/usr/bin/env bash
# Public-source cross-build only. Never execute target configure probes.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
source tools/env-build.sh
export TMPDIR="$ROOT/build-dependency-tmp"
mkdir -p "$TMPDIR" deps prefix ci-results

fetch_commit() {
  local name="$1" url="$2" commit="$3"
  test ! -e "deps/$name" || { echo "Refusing existing source directory: $name" >&2; exit 1; }
  git init -q "deps/$name"
  git -C "deps/$name" remote add origin "$url"
  git -C "deps/$name" fetch --depth 1 origin "$commit"
  git -C "deps/$name" checkout --detach FETCH_HEAD
  test "$(git -C "deps/$name" rev-parse HEAD)" = "$commit"
}

fetch_commit openssl https://github.com/openssl/openssl.git fe686e15d84334b284f883118ed92f64b409b3aa
fetch_commit ffmpeg https://github.com/FFmpeg/FFmpeg.git c7b5f1537d9c52efa50fd10d106ca015ddde1818

(
  cd deps/openssl
  CFLAGS="$PS4_CFLAGS" CC=clang-18 AR=llvm-ar-18 RANLIB=llvm-ranlib-18 \
    perl Configure linux-x86_64-clang \
      no-shared no-tests no-apps no-docs no-dso no-async no-afalgeng no-engine \
      no-ui-console no-secure-memory no-module --with-rand-seed=devrandom \
      --prefix="$PS4_PREFIX" --libdir=lib --openssldir=/app0/ssl
  make -j2 build_libs
  make install_dev
)

mkdir -p build-ffmpeg
(
  cd build-ffmpeg
  ../deps/ffmpeg/configure --prefix="$PS4_PREFIX" \
    --enable-cross-compile --arch=x86_64 --target-os=freebsd \
    --host-cc=gcc --host-ld=gcc \
    --cc="bash $ROOT/tools/ps4-cc.sh" --ld="bash $ROOT/tools/ps4-cc.sh" \
    --ar=llvm-ar-18 --ranlib=llvm-ranlib-18 --nm=llvm-nm-18 \
    --disable-x86asm --disable-autodetect --disable-everything \
    --disable-programs --disable-doc --disable-avdevice --disable-avformat \
    --disable-network --disable-swresample --enable-decoder=h264,vp8,vp9 \
    --enable-filter=yadif,scale --enable-pic --enable-pthreads \
    --disable-shared --enable-static
  make -j2
  make install
)

for library in libssl libcrypto libavcodec libavfilter libavutil libswscale; do
  test -s "$PS4_PREFIX/lib/$library.a"
done
{
  echo "project_commit=$(git rev-parse HEAD)"
  echo "openssl_commit=$(git -C deps/openssl rev-parse HEAD)"
  echo "ffmpeg_commit=$(git -C deps/ffmpeg rev-parse HEAD)"
  sha256sum "$PS4_PREFIX"/lib/*.a
} > ci-results/dependencies-manifest.txt
