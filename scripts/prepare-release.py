"""Stage only the supported reader editions and their license/checksum files.

No network access or release mutation: upload the explicit staged paths separately.
"""
import argparse
import hashlib
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
from zipfile import ZipFile, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parents[1]


def stage(version):
    if not re.fullmatch(r'v[0-9]+\.[0-9]+(?:\.[0-9]+)?(?:-[A-Za-z0-9.-]+)?', version):
        raise ValueError('Expected a version such as v1.1 or v1.1.0-rc1')
    prefix = f'buzhengjing-quanlun-{version}'
    # Explicit input list: never glob PDFs, the repository root, or cover proofs.
    editions = {'phone.pdf': f'{prefix}-phone.pdf',
                '不正经拳论.epub': f'{prefix}.epub'}
    for source in editions:
        if not (ROOT / source).is_file():
            raise FileNotFoundError(source)
    commit = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip()
    build = ROOT / 'build'
    build.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='release-', dir=build) as temporary:
        staged = Path(temporary) / 'release'
        staged.mkdir()
        for source, name in editions.items():
            shutil.copyfile(ROOT / source, staged / name)
        with ZipFile(staged / f'{prefix}-licenses.zip', 'w', ZIP_DEFLATED) as archive:
            for source in [ROOT / name for name in ('LICENSE', 'LICENSE-SCOPE.csv', 'ASSETS.org')]:
                archive.write(source, source.name)
            for source in sorted((ROOT / 'licenses').glob('*.txt')):
                archive.write(source, str(source.relative_to(ROOT)))
            archive.writestr('BUILD-INFO.txt', f'Source commit: {commit}\nVersion: {version}\n'
                             'Reader editions: phone PDF and EPUB only.\n'
                             'Run make check before publishing; retain its CI run URL.\n')
        files = sorted(staged.iterdir())
        (staged / 'SHA256SUMS').write_text(''.join(
            f'{hashlib.sha256(path.read_bytes()).hexdigest()}  {path.name}\n' for path in files))
        # Replace the dedicated generated directory so old A5 outputs cannot linger.
        target = build / 'release'
        if target.exists():
            shutil.rmtree(target)
        staged.rename(target)
    print(f'Staged phone PDF, EPUB, licenses and SHA256SUMS in {target}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--version', required=True)
    stage(parser.parse_args().version)
