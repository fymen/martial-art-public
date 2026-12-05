"""Run the complete EPUBCheck validator; do not silently skip missing tools."""
import os
from pathlib import Path
import shutil
import subprocess

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / 'build/quality'
REPORT.mkdir(parents=True, exist_ok=True)
jar = Path(os.environ.get('EPUBCHECK_JAR', ROOT / 'build/tools/epubcheck-5.4.0/epubcheck.jar'))
if jar.is_file():
    command = ['java', '-jar', str(jar)]
elif shutil.which('epubcheck'):
    command = ['epubcheck']
else:
    raise SystemExit('Install EPUBCheck 5.4.0 or set EPUBCHECK_JAR; see BUILDING.org')
subprocess.run([*command, str(ROOT / '不正经拳论.epub'), '--failonwarnings',
                '--json', str(REPORT / 'epubcheck.json')], check=True)
