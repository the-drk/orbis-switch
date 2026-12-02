#!/usr/bin/env python3
"""Compile the actual patched reporter with fixed-buffer host-only dependencies."""
from pathlib import Path
import subprocess
import sys
import tempfile

text = Path(sys.argv[1]).read_text()
start = text.index('extern std::atomic<long long> g_main_used, g_overflow_used;')
end = text.index('\nstruct ThreadDtor', start)
reporter = text[start:end]
with tempfile.TemporaryDirectory() as directory:
    root = Path(directory)
    source = root / 'report.cpp'
    source.write_text(r'''
#include <atomic>
#include <cassert>
#include <cstdarg>
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <limits>
using mspace = void*;
std::atomic<long long> g_main_used{123}, g_overflow_used{45};
size_t g_heapSize = 512, g_overflowSize = 128;
mspace g_overflow = nullptr;
bool g_overflowTried = true;
const void* t_caller = nullptr;
int g_errors = 100; // unrelated errors must not silence allocation reports
char messages[24][256];
unsigned count = 0, queries = 0;
bool recurse = false;
int32_t query_result = 0;
unsigned long long elf(const void*) { return 0x1234; }
void reportFailure(const char*, size_t);
int32_t sceKernelAvailableFlexibleMemorySize(size_t* out) {
    ++queries;
    if (query_result == 0) *out = 777;
    return query_result;
}
void heapLog(const char* format, ...) {
    assert(count < 24);
    va_list args;
    va_start(args, format);
    int length = vsnprintf(messages[count++], 256, format, args);
    va_end(args);
    assert(length >= 0 && length < 256);
    if (recurse) reportFailure("nested", 99);
}
''' + reporter + r'''
void reset() {
    count = queries = 0;
    g_allocationFailures.store(0);
    assert(!t_reportingFailure);
}
int main() {
    recurse = true;
    reportFailure("malloc", 40);
    assert(count == 3 && queries == 1);
    assert(g_allocationFailures.load() == 1);
    assert(strstr(messages[0], "malloc(40) failed, caller elf 0x1234"));
    assert(strstr(messages[1], "main usable 123 / 512 bytes"));
    assert(strstr(messages[1], "overflow usable 45 / 0 bytes"));
    assert(strstr(messages[2], "777 bytes, query 0x0; overflow attempted 1"));
    recurse = false;
    for (int i = 0; i < 20; ++i) reportFailure("malloc", 1);
    assert(count == 24 && queries == 8);
    reset();
    g_overflow = reinterpret_cast<void*>(uintptr_t{1});
    query_result = -1;
    reportFailure("memalign", std::numeric_limits<size_t>::max());
    assert(count == 3 && queries == 1);
    assert(strstr(messages[1], "overflow usable 45 / 128 bytes"));
    assert(strstr(messages[2], "0 bytes, query 0xffffffff"));
    assert(!t_reportingFailure);
    reset();
    query_result = 0;
    reportFailure("realloc", 0);
    assert(count == 3 && strstr(messages[0], "realloc(0)"));
}
''')
    subprocess.run(['clang++', '-std=c++20', '-Wall', '-Wextra', '-Werror',
                    '-fsanitize=address,undefined', '-fno-omit-frame-pointer',
                    str(source), '-o', str(root / 'test')], check=True)
    subprocess.run([str(root / 'test')], check=True)
print('PASS: actual reporter: independent limit, recursion, counters, query failure, maximum/zero sizes')
