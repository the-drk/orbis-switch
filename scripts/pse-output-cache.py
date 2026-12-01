#!/usr/bin/env python3
"""Hash-verified public PSE outputs and original provenance; never run cached code."""
import hashlib
import json
import re
from pathlib import Path
import shutil
import sys

FILES = ('eden-cli', 'eden-cli.oelf', 'eboot.bin', 'pse-core-manifest.txt',
         'pse-convert-manifest.txt', 'pse-sources-manifest.txt')


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def transfer(mode, cache, outputs, results, commit):
    cache, outputs, results = map(Path, (cache, outputs, results))
    def destination(name):
        return (results if name.endswith('.txt') else outputs) / name
    if mode == 'save':
        cache.mkdir(exist_ok=False)
        if not re.fullmatch(r'[0-9a-f]{40}', commit):
            raise ValueError('Invalid build commit')
        manifest = {'schema': 1, 'original_build_commit': commit, 'files': {}}
        for name in FILES:
            source = destination(name)
            if source.is_symlink() or not source.is_file() or not source.stat().st_size:
                raise ValueError(f'Missing output: {name}')
            shutil.copyfile(source, cache / name)
            manifest['files'][name] = digest(cache / name)
        (cache / 'provenance.json').write_text(json.dumps(manifest, indent=2))
    elif mode == 'restore':
        manifest = json.loads((cache / 'provenance.json').read_text())
        if manifest.get('schema') != 1 or not re.fullmatch(
                r'[0-9a-f]{40}', manifest.get('original_build_commit', '')):
            raise ValueError('Invalid cache provenance')
        if set(manifest['files']) != set(FILES):
            raise ValueError('Cache allowlist mismatch')
        if {p.name for p in cache.iterdir()} != {*FILES, 'provenance.json'}:
            raise ValueError('Unexpected cache contents')
        for name in FILES:
            source = cache / name
            if source.is_symlink() or not source.is_file() or not source.stat().st_size:
                raise ValueError(f'Invalid cache file: {name}')
            if digest(source) != manifest['files'][name]:
                raise ValueError(f'Cache hash mismatch: {name}')
        for name in FILES:
            target = destination(name)
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(cache / name, target)
    else:
        raise ValueError('Expected save or restore')
    results.mkdir(parents=True, exist_ok=True)
    (results / 'pse-cache-manifest.txt').write_text(json.dumps(manifest, indent=2) + '\n')


if __name__ == '__main__':
    transfer(*sys.argv[1:])
