#!/usr/bin/env python3
"""Generate and independently read back a minimal public-only package stage."""
import hashlib
import json
from pathlib import Path
import shutil
import struct
import xml.etree.ElementTree as ET
import zlib

TITLE_ID = 'ORSW00001'  # Provisional development ID, not globally reserved.
CONTENT_ID = f'IV0000-{TITLE_ID}_00-ORBISSWITCH000000'
FIELDS = {
    'APP_TYPE': 1, 'APP_VER': '00.01', 'ATTRIBUTE': 0, 'CATEGORY': 'gd',
    'CONTENT_ID': CONTENT_ID, 'DOWNLOAD_DATA_SIZE': 0, 'SYSTEM_VER': 0,
    'TITLE': 'Orbis Switch (Development)', 'TITLE_ID': TITLE_ID, 'VERSION': '00.01',
}
WIDTHS = {'APP_VER': 8, 'CATEGORY': 4, 'CONTENT_ID': 48, 'TITLE': 128,
          'TITLE_ID': 12, 'VERSION': 8}


def check(condition, message):
    if not condition:
        raise RuntimeError(message)


def make_sfo():
    keys, values, entries = bytearray(), bytearray(), bytearray()
    for key, value in sorted(FIELDS.items()):
        encoded = struct.pack('<I', value) if isinstance(value, int) else value.encode() + b'\0'
        maximum = WIDTHS.get(key, 4)
        check(len(encoded) <= maximum, 'SFO field too long')
        values.extend(b'\0' * (-len(values) % 4))
        entries.extend(struct.pack('<HHIII', len(keys), 0x404 if isinstance(value, int) else 0x204,
                                   len(encoded), maximum, len(values)))
        keys.extend(key.encode() + b'\0')
        values.extend(encoded + b'\0' * (maximum - len(encoded)))
    key_start = 20 + len(entries)
    value_start = (key_start + len(keys) + 3) & ~3
    return (struct.pack('<5I', 0x46535000, 0x101, key_start, value_start, len(FIELDS))
            + entries + keys + b'\0' * (value_start - key_start - len(keys)) + values)


def read_sfo(data):
    magic, version, key_start, value_start, count = struct.unpack_from('<5I', data)
    check(magic == 0x46535000 and version == 0x101, 'Invalid SFO header')
    check(20 + count * 16 <= key_start <= value_start <= len(data), 'Invalid SFO bounds')
    result = {}
    for i in range(count):
        key, fmt, length, maximum, offset = struct.unpack_from('<HHIII', data, 20 + i * 16)
        end = data.index(b'\0', key_start + key, value_start)
        name = data[key_start + key:end].decode()
        check(name not in result and length <= maximum and value_start + offset + maximum <= len(data),
              'Invalid SFO field bounds/duplicate')
        raw = data[value_start + offset:value_start + offset + length]
        if fmt == 0x404:
            check(length == 4, 'Invalid integer field')
            result[name] = struct.unpack('<I', raw)[0]
        else:
            check(fmt == 0x204 and raw.endswith(b'\0'), 'Invalid string field')
            result[name] = raw[:-1].decode()
    return result


def chunk(kind, data):
    return struct.pack('>I', len(data)) + kind + data + struct.pack('>I', zlib.crc32(kind + data))


def main():
    stage = Path('build-eden/package-stage')
    stage.mkdir(exist_ok=False)
    (stage / 'sce_sys').mkdir()
    eboot = Path('build-eden/bin/eboot.bin')
    shutil.copyfile(eboot, stage / 'eboot.bin')
    sfo = make_sfo()
    (stage / 'sce_sys/param.sfo').write_bytes(sfo)
    check(read_sfo((stage / 'sce_sys/param.sfo').read_bytes()) == FIELDS, 'SFO read-back mismatch')
    # Original geometric tile, generated here; no third-party artwork/fonts.
    rows = bytearray()
    for y in range(512):
        rows.append(0)
        for x in range(512):
            bright = (96 <= x < 224 and 96 <= y < 416) or (288 <= x < 416 and 96 <= y < 416)
            rows.extend((44, 190, 180) if bright else (18, 25, 40))
    png = (b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>2I5B', 512, 512, 8, 2, 0, 0, 0))
           + chunk(b'IDAT', zlib.compress(rows)) + chunk(b'IEND', b''))
    (stage / 'sce_sys/icon0.png').write_bytes(png)
    allowed = {'eboot.bin', 'sce_sys/param.sfo', 'sce_sys/icon0.png'}
    actual = {p.relative_to(stage).as_posix() for p in stage.rglob('*') if p.is_file()}
    check(actual == allowed, 'Staging allowlist mismatch')
    project = ET.Element('psproject', {'fmt': 'gp4', 'version': '1000'})
    volume = ET.SubElement(project, 'volume')
    ET.SubElement(volume, 'volume_type').text = 'pkg_ps4_app'
    ET.SubElement(volume, 'volume_id').text = TITLE_ID
    ET.SubElement(volume, 'volume_ts').text = '2026-11-30 00:00:00'
    ET.SubElement(volume, 'package', {'content_id': CONTENT_ID, 'passcode': '0' * 32,
                                    'storage_type': 'digital50', 'app_type': 'full'})
    files = ET.SubElement(project, 'files', {'img_no': '0'})
    for name in sorted(allowed):
        ET.SubElement(files, 'file', {'targ_path': name, 'orig_path': name})
    root = ET.SubElement(project, 'rootdir')
    ET.SubElement(root, 'dir', {'targ_name': 'sce_sys'})
    gp4 = stage / 'package.gp4'
    ET.ElementTree(project).write(gp4, encoding='utf-8', xml_declaration=True)
    parsed = ET.parse(gp4)
    check({node.attrib['targ_path'] for node in parsed.findall('./files/file')} == allowed,
          'GP4 file list mismatch')
    check(hashlib.sha256(eboot.read_bytes()).digest() == hashlib.sha256((stage / 'eboot.bin').read_bytes()).digest(),
          'Staged EBOOT mismatch')
    print('PASS=generated SFO read-back, explicit staging allowlist, GP4 path list, EBOOT copy hash')
    print(json.dumps(FIELDS, indent=2))
    for name in sorted(allowed | {'package.gp4'}):
        data = (stage / name).read_bytes()
        print(f'{name} size={len(data)} sha256={hashlib.sha256(data).hexdigest()}')
    print('ICON=original script-generated 512x512 RGB geometric tile')
    print('ID_STATUS=provisional; not globally reserved or checked against installed console titles')
    print('NOT_VALIDATED=PkgTool acceptance, PKG creation, console loading, data-directory isolation')


if __name__ == '__main__':
    main()
