#!/usr/bin/env bash
# Source from Linux build scripts; no machine-specific PATH changes.
ORBIS_SWITCH_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
export PS4_SDK="$ORBIS_SWITCH_ROOT/sdk-dl/orbis-sdk-v1/sdk"
export PS4_COMPAT="$ORBIS_SWITCH_ROOT/sdk-dl/orbis-sdk-v1/orbis-compat"
export PS4_OVERLAY="$ORBIS_SWITCH_ROOT/toolchain/include-overlay"
export PS4_PREFIX="$ORBIS_SWITCH_ROOT/prefix"
export PS4_CFLAGS="--target=x86_64-pc-freebsd12-elf -nostdlibinc -O2 -fPIC -funwind-tables -D__PS4__ -D__ORBIS__ -D_BSD_SOURCE=1 -U__FreeBSD__ -isysroot $PS4_SDK -isystem $PS4_OVERLAY -isystem $PS4_COMPAT/include -isystem $PS4_SDK/include -include orbis_prefix.h"
