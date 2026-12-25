#!/usr/bin/env python3
"""Host test of the growable heap in patches/pse/0010: the patched block, real dlmalloc, mocked kernel."""
from pathlib import Path
import subprocess
import sys
import tempfile

dps4 = Path(sys.argv[1]).resolve() / 'externals/ps4sup/dps4'
source = (dps4 / 'ps4_runtime.cpp').read_text()
block = source[source.index('// ORBIS-HEAP-GROW-BEGIN'):source.index('// ORBIS-HEAP-GROW-END')]

HARNESS = r'''
#include <atomic>
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <sys/mman.h>
#include <unistd.h>
#include <vector>
typedef void* mspace;
extern "C" {
mspace create_mspace_with_base(void*, size_t, int);
void* mspace_malloc(mspace, size_t);
void mspace_free(mspace, void*);
void ps4_heap_error(void*, void*, int) { abort(); }
}
static const size_t MB = 1024 * 1024;
static const int PROT_CPU_RW = 3;
static size_t freeDirect = 1200 * MB;
static size_t sceKernelGetDirectMemorySize() { return 4608 * MB; }
static int sceKernelAvailableDirectMemorySize(off_t, off_t, size_t, off_t* at, size_t* size) { *at = 0; *size = freeDirect; return 0; }
static int sceKernelAllocateDirectMemory(off_t, size_t, size_t len, size_t, int, off_t* phys) { *phys = 0; if (len > freeDirect) return 1; freeDirect -= len; return 0; }
static int sceKernelMapDirectMemory(void** addr, size_t len, int, int, off_t, size_t) {
    void* p = mmap(nullptr, len, PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_ANONYMOUS | MAP_NORESERVE, -1, 0);
    if (p == MAP_FAILED) return 1;
    *addr = p; return 0;
}
static void sceKernelMunmap(void* p, size_t n) { munmap(p, n); }
static void sceKernelReleaseDirectMemory(off_t, size_t n) { freeDirect += n; }
static void heapLog(const char* fmt, size_t mib, int n) { printf(fmt, mib, n); }
static mspace overflowHeap() { return nullptr; }
static uintptr_t g_heapBase = 0, g_overflowBase = 0;
static size_t g_heapSize = 0, g_overflowSize = 0;
//BLOCK
int main() {
    std::vector<void*> live;
    auto take = [](size_t n) { return fromOverflow(n, [&](mspace m) { return mspace_malloc(m, n); }); };
    while (void* p = take(10 * MB)) { memset(p, 1, 4096); assert(ownsPointer(p)); live.push_back(p); }
    assert(g_grownCount >= 5 && freeDirect >= kGrowFloor);   // grew, and kept the floor
    assert(grownBytes() == 1200 * MB - freeDirect);
    int outside = 0; assert(!ownsPointer(&outside));
    mspace_free(g_grown[0].msp, live.back()); live.pop_back(); // FOOTERS: any mspace argument is fine
    assert(take(10 * MB));                                     // freed memory is reused
    assert(!take(size_t{2048} * MB) && !take(SIZE_MAX));
    printf("ok: %zu blocks in %d segments, %zu MiB direct left\n", live.size(), g_grownCount, freeDirect / MB);
}
'''

with tempfile.TemporaryDirectory() as tmp:
    harness = Path(tmp) / 'harness.cpp'
    harness.write_text(HARNESS.replace('//BLOCK', block))
    subprocess.run(['cc', '-O1', '-c', str(dps4 / 'ps4_dlmalloc.c'), '-I', str(dps4), '-o', f'{tmp}/dl.o'], check=True)
    subprocess.run(['c++', '-std=c++20', '-O1', str(harness), f'{tmp}/dl.o', '-lpthread', '-o', f'{tmp}/t'], check=True)
    subprocess.run([f'{tmp}/t'], check=True)
