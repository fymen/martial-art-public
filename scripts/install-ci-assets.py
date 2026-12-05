"""Install checksum-pinned official fonts and EPUBCheck for the Linux CI job.

Binary tools/fonts remain outside the source index and are not CI artifacts.
"""
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import tarfile
import urllib.request
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
TOOLS = ROOT / 'build/tools'
FONTS = Path.home() / '.local/share/fonts/martial-art'
TOOLS.mkdir(parents=True, exist_ok=True)
FONTS.mkdir(parents=True, exist_ok=True)
for name, entry in json.loads((ROOT / 'scripts/ci-assets.json').read_text()).items():
    path = TOOLS / Path(entry['url']).name
    algorithm = 'sha256' if 'sha256' in entry else 'sha512'
    if not path.exists() or hashlib.new(algorithm, path.read_bytes()).hexdigest() != entry[algorithm]:
        with urllib.request.urlopen(entry['url'], timeout=120) as source, path.open('wb') as target:
            shutil.copyfileobj(source, target)
    if hashlib.new(algorithm, path.read_bytes()).hexdigest() != entry[algorithm]:
        raise ValueError(f'Checksum mismatch: {name}')
    if name == 'calibre':
        destination = TOOLS / 'calibre'
        destination.mkdir(exist_ok=True)
        with tarfile.open(path) as archive:
            archive.extractall(destination, filter='data')
    elif name == 'epubcheck':
        with ZipFile(path) as archive:
            for member in archive.infolist():
                if not (TOOLS / member.filename).resolve().is_relative_to(TOOLS.resolve()):
                    raise ValueError('Unsafe archive member')
            archive.extractall(TOOLS)
    elif path.suffix == '.zip':
        with ZipFile(path) as archive:
            for font in entry['fonts']:
                member = next(p for p in archive.namelist() if Path(p).name == font)
                (FONTS / font).write_bytes(archive.read(member))
    else:
        shutil.copy2(path, FONTS / path.name)
    print(f'Installed {name} {entry["version"]}; {algorithm.upper()} verified')
subprocess.run(['fc-cache', '-f', str(FONTS)], check=True)
