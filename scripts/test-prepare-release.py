"""Check the reader release boundary without rebuilding the books."""
import hashlib
import importlib.util
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from zipfile import ZipFile

spec = importlib.util.spec_from_file_location('prepare_release', Path(__file__).with_name('prepare-release.py'))
release = importlib.util.module_from_spec(spec)
spec.loader.exec_module(release)


class ReleaseStaging(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        self.root_patch = patch.object(release, 'ROOT', self.root)
        self.root_patch.start()
        self.addCleanup(self.root_patch.stop)
        commit_patch = patch.object(release.subprocess, 'check_output', return_value='a' * 40)
        commit_patch.start()
        self.addCleanup(commit_patch.stop)
        for name in ('phone.pdf', '不正经拳论.epub', 'book.pdf', 'old-a5.pdf',
                     'LICENSE', 'LICENSE-SCOPE.csv', 'ASSETS.org'):
            (self.root / name).write_bytes(name.encode())
        (self.root / 'licenses').mkdir()
        (self.root / 'licenses/Apache-2.0.txt').write_text('license')
        self.target = self.root / 'build/release'
        self.target.mkdir(parents=True)
        (self.target / 'stale-a5.pdf').write_bytes(b'stale')

    def test_only_supported_editions_and_licenses_survive_repeated_staging(self):
        for version in ('v1.1', 'v1.2.0-rc1'):
            release.stage(version)
            prefix = f'buzhengjing-quanlun-{version}'
            expected = {f'{prefix}-phone.pdf', f'{prefix}.epub',
                        f'{prefix}-licenses.zip', 'SHA256SUMS'}
            self.assertEqual({p.name for p in self.target.iterdir()}, expected)
            self.assertEqual((self.target / f'{prefix}-phone.pdf').read_bytes(), b'phone.pdf')
            self.assertEqual((self.target / f'{prefix}.epub').read_bytes(), '不正经拳论.epub'.encode())
            lines = (self.target / 'SHA256SUMS').read_text().splitlines()
            self.assertEqual(len(lines), 3)
            for line in lines:
                digest, name = line.split('  ')
                self.assertEqual(hashlib.sha256((self.target / name).read_bytes()).hexdigest(), digest)
            with ZipFile(self.target / f'{prefix}-licenses.zip') as archive:
                self.assertEqual(set(archive.namelist()), {'LICENSE', 'LICENSE-SCOPE.csv',
                                 'ASSETS.org', 'licenses/Apache-2.0.txt', 'BUILD-INFO.txt'})
                self.assertIn(('a' * 40).encode(), archive.read('BUILD-INFO.txt'))

    def test_invalid_version_cannot_modify_staging(self):
        for version in ('', '../escape', 'v1.1/escape'):
            with self.assertRaises(ValueError):
                release.stage(version)
        self.assertEqual((self.target / 'stale-a5.pdf').read_bytes(), b'stale')

    def test_missing_edition_does_not_replace_staging(self):
        (self.root / 'phone.pdf').unlink()
        with self.assertRaises(FileNotFoundError):
            release.stage('v1.1')
        self.assertEqual((self.target / 'stale-a5.pdf').read_bytes(), b'stale')


if __name__ == '__main__':
    unittest.main()
