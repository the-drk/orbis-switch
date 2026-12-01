#!/usr/bin/env python3
"""Synthetic cache tests only: no emulator, SDK, container or private assets."""
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest

SPEC = importlib.util.spec_from_file_location('pse_cache', Path(__file__).with_name('pse-output-cache.py'))
CACHE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(CACHE)
COMMIT = 'a' * 40


class CacheTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.cache = self.root / 'cache'
        self.outputs = self.root / 'outputs'
        self.results = self.root / 'results'
        self.outputs.mkdir()
        self.results.mkdir()
        for name in CACHE.FILES:
            folder = self.results if name.endswith('.txt') else self.outputs
            (folder / name).write_bytes(('synthetic-' + name).encode())

    def save(self):
        CACHE.transfer('save', self.cache, self.outputs, self.results, COMMIT)

    def restore(self):
        CACHE.transfer('restore', self.cache, self.root / 'restored', self.root / 'reports', 'b' * 40)

    def test_round_trip_preserves_original_commit_and_symbols(self):
        self.save()
        self.restore()
        for name in CACHE.FILES:
            folder = 'reports' if name.endswith('.txt') else 'restored'
            self.assertEqual((self.root / folder / name).read_bytes(), (self.cache / name).read_bytes())
        report = json.loads((self.root / 'reports/pse-cache-manifest.txt').read_text())
        self.assertEqual(report['original_build_commit'], COMMIT)

    def test_corruption_fails_before_any_restore(self):
        self.save()
        (self.cache / 'eboot.bin').write_bytes(b'corrupt')
        with self.assertRaisesRegex(ValueError, 'hash mismatch'):
            self.restore()
        self.assertFalse((self.root / 'restored').exists())

    def test_missing_cache_fails(self):
        with self.assertRaises(FileNotFoundError):
            self.restore()

    def test_missing_debug_elf_cannot_be_saved(self):
        (self.outputs / 'eden-cli').unlink()
        with self.assertRaisesRegex(ValueError, 'Missing output'):
            self.save()

    def test_extra_file_rejected(self):
        self.save()
        (self.cache / 'unexpected').write_bytes(b'not allowed')
        with self.assertRaisesRegex(ValueError, 'Unexpected cache contents'):
            self.restore()

    def test_allowlist_rejected(self):
        self.save()
        path = self.cache / 'provenance.json'
        manifest = json.loads(path.read_text())
        manifest['files']['../outside'] = '0' * 64
        path.write_text(json.dumps(manifest))
        with self.assertRaisesRegex(ValueError, 'allowlist mismatch'):
            self.restore()

    def test_invalid_provenance_rejected(self):
        self.save()
        path = self.cache / 'provenance.json'
        manifest = json.loads(path.read_text())
        manifest['original_build_commit'] = 'unknown'
        path.write_text(json.dumps(manifest))
        with self.assertRaisesRegex(ValueError, 'Invalid cache provenance'):
            self.restore()


if __name__ == '__main__':
    unittest.main()
