#!/usr/bin/env python3
"""Read-only public PKG envelope/metadata checks; never execute/extract payloads."""
import argparse
import hashlib
import json
from pathlib import Path
import struct


def require(ok, message):
    if not ok:
        raise ValueError(message)


def inspect(data, expected_hash, content_id):
    require(hashlib.sha256(data).hexdigest() == expected_hash, 'Package SHA-256 mismatch')

    def region(offset, size):
        require(0 <= offset <= len(data) and 0 <= size <= len(data) - offset,
                'PKG region outside file')
        return data[offset:offset + size]

    def number(fmt, offset):
        return struct.unpack(fmt, region(offset, struct.calcsize(fmt)))[0]

    require(region(0, 4) == b'\x7fCNT', 'Not a CNT package')
    require(number('>Q', 0x430) == len(data), 'Declared package size mismatch')
    declared_id = region(0x40, 48).split(b'\0', 1)[0].decode('ascii')
    require(declared_id == content_id, 'Content ID mismatch')
    require(number('>I', 0x74) == 0x1A, 'Not an application package')
    count, table = number('>I', 0x10), number('>I', 0x18)
    require(0 < count <= 4096 and table >= 0x1000, 'Invalid PKG table layout')
    region(table, count * 32)
    for offset_field in (0x20, 0x410):
        offset, size = number('>Q', offset_field), number('>Q', offset_field + 8)
        require(size > 0, 'Missing body/PFS region')
        region(offset, size)
    entries = {}
    for i in range(count):
        ident, name, flags1, flags2, offset, size = struct.unpack(
            '>6I', region(table + i * 32, 24))
        require(ident not in entries, 'Duplicate PKG entry ID')
        region(offset, size)
        entries[ident] = (flags1, offset, size)

    def entry(ident):
        require(ident in entries, f'Missing metadata entry {ident:#x}')
        flags, offset, size = entries[ident]
        require(not flags & 0x80000000, 'Required metadata is encrypted')
        return region(offset, size)

    sfo = entry(0x1000)
    require(len(sfo) >= 20, 'Truncated SFO')
    magic, version, keys, values, fields = struct.unpack_from('<5I', sfo)
    require(magic == 0x46535000 and version == 0x101, 'Invalid SFO header')
    require(0 < fields <= 256 and 20 + fields * 16 <= keys <= values <= len(sfo),
            'Invalid SFO table bounds')
    decoded = {}
    for i in range(fields):
        key, fmt, length, maximum, offset = struct.unpack_from('<HHIII', sfo, 20 + i * 16)
        start = keys + key
        require(keys <= start < values, 'SFO key outside key table')
        end = sfo.find(b'\0', start, values)
        require(end >= start, 'Unterminated SFO key')
        name = sfo[start:end].decode('utf-8')
        require(name not in decoded and 0 < length <= maximum and
                offset <= len(sfo) - values and maximum <= len(sfo) - values - offset,
                'Invalid SFO value bounds/duplicate')
        raw = sfo[values + offset:values + offset + length]
        if fmt == 0x404:
            require(length == 4, 'Invalid SFO integer')
            value = struct.unpack('<I', raw)[0]
        else:
            require(fmt == 0x204 and raw[-1:] == b'\0', 'Invalid SFO string')
            value = raw[:-1].decode('utf-8')
        decoded[name] = value
    for key, value in {'CONTENT_ID': content_id, 'TITLE_ID': content_id[7:16],
                       'APP_VER': '00.01', 'CATEGORY': 'gd'}.items():
        require(decoded.get(key) == value, f'Unexpected SFO {key}')
    require(decoded.get('ATTRIBUTE') == 0, 'Unexpected Pro/other SFO attributes')
    png = entry(0x1200)
    require(png[:16] == b'\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR' and len(png) >= 33,
            'Invalid icon PNG header')
    require(struct.unpack_from('>II', png, 16) == (512, 512), 'Unexpected icon dimensions')
    return {'sha256': expected_hash, 'size': len(data), 'content_id': declared_id,
            'metadata_entries': len(entries), 'sfo': decoded,
            'icon_sha256': hashlib.sha256(png).hexdigest(),
            'PASS': 'package hash, declared size/identity, bounded metadata/body/PFS, SFO and icon header',
            'NOT_VALIDATED': 'PFS file inventory/decryption, EBOOT identity, complete PNG integrity, '
                             'cryptographic signatures, installability, console execution'}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('package', type=Path)
    parser.add_argument('--sha256', required=True)
    parser.add_argument('--content-id', required=True)
    args = parser.parse_args()
    print(json.dumps(inspect(args.package.read_bytes(), args.sha256, args.content_id), indent=2))
