#!/usr/bin/env python3
"""Static SCE table decoding; no target execution or proprietary symbol database."""
import base64
from collections import Counter
import hashlib
from pathlib import Path
import struct
import sys


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


class Elf:
    def __init__(self, path):
        self.data = Path(path).read_bytes()
        require(self.data[:6] == b'\x7fELF\x02\x01', 'Expected little-endian ELF64')
        offset = struct.unpack_from('<Q', self.data, 32)[0]
        size, count = struct.unpack_from('<HH', self.data, 54)
        require(size == 56 and 0 < count < 128, 'Invalid program-header layout')
        self.programs = [struct.unpack('<II6Q', self.slice(offset + i * size, size))
                         for i in range(count)]

    def slice(self, offset, size):
        require(0 <= offset <= len(self.data) and 0 <= size <= len(self.data) - offset,
                'Table outside file bounds')
        return self.data[offset:offset + size]


def string(table, offset):
    require(0 <= offset < len(table), 'String offset outside table')
    end = table.find(b'\0', offset)
    require(end >= offset, 'Unterminated string')
    return table[offset:end].decode('ascii')


def original_imports(elf):
    offset = struct.unpack_from('<Q', elf.data, 40)[0]
    size, count = struct.unpack_from('<HH', elf.data, 58)
    require(size == 64 and count > 0, 'Invalid section headers')
    sections = [struct.unpack('<II4QII2Q', elf.slice(offset + i * size, size))
                for i in range(count)]
    dynsym = [s for s in sections if s[1] == 11]
    require(len(dynsym) == 1, 'Expected one original dynamic symbol table')
    section = dynsym[0]
    require(section[9] == 24 and section[5] % 24 == 0, 'Invalid original symbols')
    linked = sections[section[6]]
    strings = elf.slice(linked[4], linked[5])
    names = []
    for pos in range(section[4], section[4] + section[5], 24):
        name, info, other, index, value, length = struct.unpack('<IBBHQQ', elf.slice(pos, 24))
        if name and index == 0:
            names.append(string(strings, name))
    return names


def nid(name):
    if name.startswith('__PS4_NID_'):
        return name.split('_NID_', 1)[1].replace('_plus', '+').replace('_minus', '-')
    suffix = bytes.fromhex('518D64A635DED8C1E6B039B1C3E55230')
    hashed = hashlib.sha1(name.encode() + suffix).digest()[:8][::-1]
    return base64.b64encode(hashed).decode().rstrip('=').replace('/', '-')


def main(argv=None):
    # Optional: inspect-orbis-imports.py ORIGINAL_ELF CONVERTED_OELF (defaults: the main target's paths).
    argv = list(sys.argv[1:] if argv is None else argv)
    require(len(argv) in (0, 2), 'usage: inspect-orbis-imports.py [ORIGINAL_ELF CONVERTED_OELF]')
    original_path, converted_path = argv or ('build-eden/bin/eden-ps4', 'build-eden/bin/eden-ps4.oelf')
    original = Elf(original_path)
    converted = Elf(converted_path)
    segments = [p for p in converted.programs if p[0] == 0x61000000]
    dynamics = [p for p in converted.programs if p[0] == 2]
    require(len(segments) == len(dynamics) == 1, 'Expected SCE dynlib and dynamic segments')
    base, extent = segments[0][2], segments[0][5]
    tags = []
    dynamic = dynamics[0]
    for pos in range(dynamic[2], dynamic[2] + dynamic[5], 16):
        tag, value = struct.unpack('<QQ', converted.slice(pos, 16))
        if not tag:
            break
        tags.append((tag, value))
    else:
        raise RuntimeError('Missing dynamic terminator')

    def single(tag):
        values = [v for t, v in tags if t == tag]
        require(len(values) == 1, f'Expected one tag {tag:#x}')
        return values[0]

    def table(offset, length):
        require(offset <= extent and length <= extent - offset, 'SCE table outside dynlib segment')
        return converted.slice(base + offset, length)

    strings = table(single(0x61000035), single(0x61000037))
    libraries, modules = {}, {}
    for tag, value in tags:
        if tag == 1:
            print(f'needed={string(strings, value)}')
        if tag in (0x6100000F, 0x61000015):
            identifier = value >> 48
            name = string(strings, value & 0xFFFFFFFF)
            destination = modules if tag == 0x6100000F else libraries
            require(identifier not in destination and name, 'Duplicate/empty import identity')
            destination[identifier] = name
            print(f'{"module" if tag == 0x6100000F else "library"} id={identifier} name={name}')
    require(libraries and modules, 'No imported libraries/modules')
    require(single(0x6100003B) == 24, 'Unexpected SCE symbol size')
    symbols = table(single(0x61000039), single(0x6100003F))
    require(len(symbols) % 24 == 0, 'Truncated SCE symbol table')
    encoding = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+-'
    found = []
    for pos in range(0, len(symbols), 24):
        name, info, other, section, value, size = struct.unpack_from('<IBBHQQ', symbols, pos)
        if not name or section != 0:
            continue
        encoded = string(strings, name)
        fields = encoded.split('#')
        require(len(fields) == 3 and len(fields[1]) == len(fields[2]) == 1,
                f'Unexpected encoded import: {encoded}')
        lib, mod = encoding.index(fields[1]), encoding.index(fields[2])
        require(lib in libraries and mod in modules, 'Import references unknown library/module')
        found.append(fields[0])
        print(f'import={encoded} library={libraries[lib]} module={modules[mod]}')
    names = original_imports(original)
    expected = Counter(nid(name) for name in names)
    actual = Counter(found)
    require(actual == expected, f'NID mismatch missing={expected - actual} extra={actual - expected}')
    print(f'PASS={len(names)} original undefined symbols match converted NIDs and valid import identities')
    print('NOT_VALIDATED=console export availability, firmware compatibility, runtime loading')


if __name__ == '__main__':
    main()
