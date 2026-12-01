#!/usr/bin/env python3
"""Compile actual patched header with minimal type/container stubs, no emulator."""
from pathlib import Path
import subprocess
import sys
import tempfile

header = Path(sys.argv[1]).resolve()
with tempfile.TemporaryDirectory() as directory:
    root = Path(directory)
    (root / 'common/container').mkdir(parents=True)
    (root / 'common/common_types.h').write_text(
        '#include <cstdint>\n#include <cstddef>\nusing u64=uint64_t; using s32=int32_t;\n')
    (root / 'common/container/unordered_map.h').write_text(
        '#include <unordered_map>\nnamespace Common { template<class K,class V> '
        'using unordered_map=std::unordered_map<K,V>; }\n')
    source = root / 'test.cpp'
    source.write_text(r'''
#include <cassert>
#include <cstring>
#include <new>
#include "channel_state_cache.h"
namespace VideoCommon {
template<class P> ChannelSetupCaches<P>::~ChannelSetupCaches() = default;
template<class P> void ChannelSetupCaches<P>::CreateChannel(Tegra::Control::ChannelState&) {}
template<class P> void ChannelSetupCaches<P>::BindToChannel(s32) {}
}
struct State {};
struct Cache : VideoCommon::ChannelSetupCaches<State> {
    bool Empty() const { return channel_state == nullptr; }
    void Bind(State& state) { channel_state = &state; }
};
int main() {
    for (unsigned char pattern : {0x55, 0xaa, 0xff}) {
        alignas(Cache) unsigned char storage[sizeof(Cache)];
        std::memset(storage, pattern, sizeof(storage));
        Cache* cache = new (storage) Cache;
        assert(cache->Empty());
        State state;
        cache->Bind(state);
        assert(!cache->Empty());
        cache->~Cache();
    }
}
''')
    subprocess.run(['clang++', '-std=c++20', '-Wall', '-Wextra', '-Werror',
                    '-fsanitize=address,undefined', '-fno-omit-frame-pointer',
                    '-I', str(root), '-I', str(header.parent), str(source),
                    '-o', str(root / 'test')], check=True)
    subprocess.run([str(root / 'test')], check=True)
print('PASS: actual header initializes pointer over three poisoned storage patterns; bind still works')
