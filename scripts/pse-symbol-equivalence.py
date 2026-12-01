#!/usr/bin/env python3
"""Compare public candidate code with cached build symbols; no runtime logs as inputs."""
import importlib.util
from pathlib import Path
import struct
import subprocess
import sys

spec = importlib.util.spec_from_file_location('payload', Path(__file__).with_name('inspect-pkg-payload.py'))
payload = importlib.util.module_from_spec(spec)
spec.loader.exec_module(payload)
old = payload.main(sys.argv[1])  # Fixed package hash, full payload and public module gates.
elf_path = Path(sys.argv[2])
elf = elf_path.read_bytes()
assert elf[:6] == b'\x7fELF\x02\x01'


def loads(data, offset):
    phoff = struct.unpack_from('<Q', data, offset + 32)[0]
    size, count = struct.unpack_from('<HH', data, offset + 54)
    assert size == 56 and 0 < count < 128
    result = {}
    for i in range(count):
        kind, flags, fileoff, va, _, length, _, _ = struct.unpack_from('<II6Q', data, offset + phoff + i * size)
        if kind == 1 and flags & 1:
            result[i] = (fileoff, va, length)
    return result


count = struct.unpack_from('<H', old, 24)[0]
old_loads = loads(old, 32 + count * 32)
new_loads = loads(elf, 0)
segments = []
for i in range(count):
    props, offset, size, _ = struct.unpack_from('<4Q', old, 32 + i * 32)
    index = props >> 20 & 0xfff
    if props & 0x800 and index in old_loads:
        _, va, length = old_loads[index]
        assert size == length and offset + size <= len(old)
        segments.append((va, old[offset:offset + size]))


def code(data, entries, address, size):
    for fileoff, va, length in entries.values():
        if va <= address and address + size <= va + length:
            return data[fileoff + address - va:fileoff + address - va + size]
    return None


print('scope=public symbol/code comparison only; same-address byte match is not root-cause proof')
for va, raw in segments:
    print(f'executable_segment va={va:x} size={len(raw)} entire_match={code(elf, new_loads, va, len(raw)) == raw}')
symbols = subprocess.check_output(['nm', '--defined-only', '--print-size', '--numeric-sort', '--demangle', str(elf_path)], text=True)
for line in symbols.splitlines():
    fields = line.split(None, 3)
    if len(fields) != 4 or fields[2] not in ('t', 'T', 'w', 'W'):
        continue
    address, size = int(fields[0], 16), int(fields[1], 16)
    if not size:
        continue
    current = code(elf, new_loads, address, size)
    previous = next((raw[address - va:address - va + size] for va, raw in segments
                     if va <= address and address + size <= va + len(raw)), None)
    print(f'{address:016x} {size:016x} match={current is not None and current == previous} {fields[3]}')
