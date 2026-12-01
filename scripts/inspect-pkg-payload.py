#!/usr/bin/env python3
"""Inspect only our fixed public-source, zero-development-passcode candidate."""
import hashlib
import hmac
import json
from pathlib import Path
import struct
import sys
import urllib.request
import zlib

from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes

HASH = '3676fb052e37174cdc4e9a1d0c2097895d86a136ff325765b0fd632c39dc20d4'
CID = 'IV0000-SWEM00001_00-SWITCHEMU0000000'
EBOOT = 'f4759880c7ed427db78f149187ab2ed598dc05df26ed2c48ce61bbdbad09330e'


def check(ok, message):
    if not ok:
        raise ValueError(message)


def cut(data, offset, size):
    check(0 <= offset <= len(data) and 0 <= size <= len(data) - offset, 'Out-of-bounds region')
    return data[offset:offset + size]


def num(data, fmt, offset):
    return struct.unpack(fmt, cut(data, offset, struct.calcsize(fmt)))[0]


def pfsc(data):
    if data[:4] != b'PFSC':
        return data
    block = num(data, '<I', 12)
    check(block == num(data, '<Q', 16) and block == 0x10000, 'Unsupported PFSC block size')
    table, length = num(data, '<Q', 24), num(data, '<Q', 40)
    check(0 < length <= 256 * 1024 * 1024 and length % block == 0, 'Unsupported PFSC length')
    offsets = struct.unpack('<' + 'Q' * (length // block + 1),
                            cut(data, table, (length // block + 1) * 8))
    result = bytearray()
    for a, b in zip(offsets, offsets[1:]):
        check(table + len(offsets) * 8 <= a < b <= len(data), 'Invalid PFSC sector bounds')
        raw = cut(data, a, b - a)
        if len(raw) != block:
            decoder = zlib.decompressobj()
            raw = decoder.decompress(raw, block + 1)
            check(decoder.eof and not decoder.unconsumed_tail, 'Invalid PFSC deflate stream')
        check(len(raw) == block, 'PFSC decoded size mismatch')
        result.extend(raw)
    return bytes(result)


class Pfs:
    def __init__(self, data):
        check(num(data, '<Q', 0) == 1 and num(data, '<Q', 8) == 20130315, 'Invalid PFS header')
        self.mode = num(data, '<H', 28)
        check(not self.mode & 6, 'Encrypted or 64-bit PFS not supported here')
        self.block = num(data, '<I', 32)
        check(self.block == 0x10000, 'Unsupported PFS block size')
        count, sectors = num(data, '<Q', 48), num(data, '<Q', 64)
        check(0 < count <= 4096 and 0 < sectors <= 128, 'Invalid inode counts')
        self.data = data
        self.stride = 0x2C8 if self.mode & 1 else 0xA8
        per = self.block // self.stride
        check(sectors * per >= count, 'Insufficient inode blocks')
        self.inodes = [cut(data, self.block * (1 + i // per) + (i % per) * self.stride,
                           self.stride) for i in range(count)]

    def read(self, index):
        check(0 <= index < len(self.inodes), 'Invalid inode reference')
        inode = self.inodes[index]
        size, compressed = num(inode, '<Q', 8), num(inode, '<Q', 16)
        blocks = num(inode, '<I', 96)
        check(0 < blocks <= len(self.data) // self.block and size <= blocks * self.block,
              'Invalid inode extent')
        if self.mode & 1:
            pointers = [num(inode, '<i', 100 + i * 36 + 32) for i in range(17)]
        else:
            pointers = [num(inode, '<i', 100 + i * 4) for i in range(17)]
        if blocks == 1 or pointers[1] == -1:
            indices = range(pointers[0], pointers[0] + blocks)
        else:
            check(self.mode & 1 and blocks <= 12 + self.block // 36,
                  'Unsupported noncontiguous extent layout')
            indices = pointers[:min(12, blocks)]
            for i in range(max(0, blocks - 12)):
                indices.append(num(self.data, '<i', pointers[12] * self.block + i * 36 + 32))
        payload = b''.join(cut(self.data, b * self.block, self.block) for b in indices)
        check(size <= 256 * 1024 * 1024, 'File too large')
        return payload[:size], compressed

    def files(self):
        result, visited = {}, set()

        def walk(index, path, depth):
            check(depth <= 16 and index not in visited, 'Directory cycle/depth limit')
            visited.add(index)
            data, _ = self.read(index)
            names = set()
            for sector in range(0, len(data), self.block):
                pos, end = sector, min(sector + self.block, len(data))
                while pos + 16 <= end:
                    ino, kind, length, extent = struct.unpack('<4I', cut(data, pos, 16))
                    if extent == 0:
                        break
                    check(16 <= extent <= end - pos and extent % 8 == 0 and
                          0 < length <= extent - 16, 'Invalid directory record')
                    name = cut(data, pos + 16, length).decode('ascii')
                    pos += extent
                    if kind in (4, 5):
                        check(name in ('.', '..'), 'Invalid dot record')
                        continue
                    check(name not in names and name not in ('.', '..') and
                          '/' not in name and '\\' not in name and '\0' not in name,
                          'Unsafe/duplicate path')
                    names.add(name)
                    full = f'{path}/{name}' if path else name
                    check(kind in (2, 3), 'Unsupported directory entry type')
                    if kind == 3:
                        walk(ino, full, depth + 1)
                    else:
                        check(full not in result, 'Duplicate file')
                        result[full] = self.read(ino)
        walk(0, '', 0)
        return result


def main(path):
    pkg = Path(path).read_bytes()
    check(hashlib.sha256(pkg).hexdigest() == HASH, 'Not the fixed public candidate')
    offset, size = num(pkg, '>Q', 0x410), num(pkg, '>Q', 0x418)
    outer = bytearray(cut(pkg, offset, size))
    mode = num(outer, '<H', 28)
    check(mode & 4 and num(outer, '<I', 32) == 0x10000, 'Unexpected outer PFS mode')
    # Only the public development passcode chosen by the package builder; no console keys.
    sha = lambda b: hashlib.sha256(b).digest()
    ekpfs = sha(sha(struct.pack('>I', 1)) + sha(CID.encode().ljust(48, b'\0')) + b'0' * 32)
    key = hmac.digest(ekpfs, struct.pack('<I', 1) + outer[0x370:0x380], 'sha256')
    # First PFS block is plaintext; XTS sector numbers are absolute within PFS.
    for sector in range(0x10000 // 0x1000, len(outer) // 0x1000):
        start = sector * 0x1000
        decrypt = Cipher(algorithms.AES(key[16:] + key[:16]),
                         modes.XTS(sector.to_bytes(16, 'little'))).decryptor()
        outer[start:start + 0x1000] = decrypt.update(outer[start:start + 0x1000]) + decrypt.finalize()
    struct.pack_into('<H', outer, 28, mode & ~4)
    outer_files = Pfs(bytes(outer)).files()
    print('outer_files=' + json.dumps(sorted(outer_files)), flush=True)
    candidates = [(name, data) for name, (data, _) in outer_files.items()
                  if name.startswith('uroot/')]
    check(len(candidates) == 1, 'Expected one inner PFS file')
    inner = Pfs(pfsc(candidates[0][1])).files()
    payload = {name.removeprefix('uroot/'): value for name, value in inner.items()
               if name.startswith('uroot/')}
    for name, (data, compressed) in sorted(payload.items()):
        check(compressed == len(data), 'Compressed inner file unsupported')
        print(f'file={name} size={len(data)} sha256={sha(data).hex()}', flush=True)
    # SFO/icon are public PKG metadata entries, not files in this inner PFS.
    modules = {
        'sce_module/libSceFios2.prx': '905cf6b7c699eccb6b95291fc4dcaf5ce2d2605f450f36496d9b973777afa745',
        'sce_module/libc.prx': '8ac205d14351edb241238b372b2f1c3350a6385a271483d4867fe9a33bc6e4d3',
    }
    # Require independent byte equality with the pinned public OpenOrbis samples,
    # not merely a familiar filename or the hash observed in this package.
    revision = '0a1aaf9dd4a92695538bdeb09fb056d06dd11725'
    for name, expected in modules.items():
        url = ('https://raw.githubusercontent.com/OpenOrbis/OpenOrbis-PS4-Toolchain/'
               + revision + '/samples/piglet/' + name)
        with urllib.request.urlopen(url, timeout=30) as response:
            public = response.read(1024 * 1024)
        check(sha(public).hex() == expected, 'Public SDK sample hash mismatch')
        check(name in payload and payload[name][0] == public, 'Packaged SDK sample mismatch')
        print(f'module_source={name} OpenOrbis={revision} byte_match=PASS', flush=True)
    allowed = {'eboot.bin', 'version.txt', 'sce_sys/keystone', *modules}
    check(set(payload) == allowed, 'Payload allowlist mismatch')
    eboot = payload['eboot.bin'][0]
    check(sha(eboot).hex() == EBOOT and eboot[:4] == bytes.fromhex('4f153d1d'),
          'Packaged EBOOT differs from conversion manifest')
    check(payload['version.txt'][0] == b'00.01\n', 'Packaged version mismatch')
    print('PASS=inner payload allowlist and packaged EBOOT matches same-run conversion hash')
    print('NOT_VALIDATED=signature authenticity, installability, firmware exports, console execution')
    return eboot


if __name__ == '__main__':
    main(sys.argv[1])
