#!/usr/bin/env python3
"""Snapshot/restore an explicit public-output allowlist, with original provenance."""
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / '.ci-build-cache'
FILES = [
    'build-eden/bin/eden-ps4',
    'build-eden/bin/eden-ps4.oelf',
    'build-eden/bin/eboot.bin',
    'sdk-dl/orbis-sdk-v1/orbis-compat/cmake/ps4-openorbis.cmake',
    'sdk-dl/orbis-sdk-v1/orbis-compat/cmake/ps4-package.cmake',
    *[f'ci-results/{name}-manifest.txt' for name in (
        'bootstrap', 'dependencies', 'core-inputs', 'core-output', 'lz4-output')],
]


def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def main(mode):
    if mode == 'save':
        CACHE.mkdir(exist_ok=False)
        manifest = {
            'build_commit': subprocess.check_output(
                ['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip(),
            'files': {},
        }
        for name in FILES:
            source = ROOT / name
            if not source.is_file() or not source.stat().st_size:
                raise RuntimeError(f'Missing build output: {name}')
            target = CACHE / name
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, target)
            manifest['files'][name] = digest(target)
        (CACHE / 'provenance.json').write_text(json.dumps(manifest, indent=2))
    elif mode == 'restore':
        manifest = json.loads((CACHE / 'provenance.json').read_text())
        if set(manifest['files']) != set(FILES):
            raise RuntimeError('Cache allowlist mismatch')
        # Validate everything before restoring anything. Never execute cached code.
        for name in FILES:
            if digest(CACHE / name) != manifest['files'][name]:
                raise RuntimeError(f'Cache hash mismatch: {name}')
        for name in FILES:
            target = ROOT / name
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(CACHE / name, target)
    else:
        raise RuntimeError('Expected save or restore')
    results = ROOT / 'ci-results'
    results.mkdir(exist_ok=True)
    (results / 'cache-reuse-manifest.txt').write_text(
        f'mode={mode}\noriginal_build_commit={manifest["build_commit"]}\n'
        'scope=public outputs only; original build manifests preserved\n'
        + json.dumps(manifest, indent=2) + '\n')


if __name__ == '__main__':
    main(sys.argv[1])
