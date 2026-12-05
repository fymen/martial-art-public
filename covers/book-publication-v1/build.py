"""Build the A5 publication-cover sample using native type and a vector emblem."""
import shutil
from pathlib import Path
import json
import re
import subprocess
import hashlib

# ImageMagick 7 uses magick; Ubuntu 24.04 supplies ImageMagick 6 convert.
MAGICK = shutil.which('magick') or shutil.which('convert')
if not MAGICK:
    raise RuntimeError('ImageMagick 6 or 7 is required')

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUTPUT = ROOT / 'covers/book-publication-v1'
OUTPUT.mkdir(parents=True, exist_ok=True)
source = HERE / 'cover-a5.tex'
for n in (1, 2):
    with (OUTPUT / f'build-{n}.log').open('w') as log:
        subprocess.run(['xelatex', '-interaction=nonstopmode', '-halt-on-error',
                        f'-output-directory={OUTPUT}', str(source)], cwd=ROOT,
                       stdout=log, stderr=subprocess.STDOUT, check=True)
pdf = OUTPUT / 'cover-a5.pdf'
info = subprocess.check_output(['pdfinfo', str(pdf)], text=True)
assert re.search(r'Pages:\s+1\b', info), info
log = (OUTPUT / 'cover-a5.log').read_text()
assert not any(x in log for x in ['Missing character:', 'Overfull \\hbox', 'Overfull \\vbox'])
text = subprocess.check_output(['pdftotext', str(pdf), '-'], text=True)
plain = re.sub(r'\s+', '', text)
for required in ['不正经拳论', '内家拳研习心得', '风茂著', '不正经拳社出品']:
    assert required in plain, required
images = subprocess.check_output(['pdfimages', '-list', str(pdf)], text=True)
assert len(images.strip().splitlines()) == 2, 'Cover PDF unexpectedly contains a raster image'
subprocess.run(['pdftoppm', '-f', '1', '-l', '1', '-singlefile', '-r', '400',
                '-png', str(pdf), str(OUTPUT / 'cover-a5')], check=True)
subprocess.run([MAGICK, str(OUTPUT / 'cover-a5.png'), '-quality', '96',
                str(OUTPUT / 'cover-a5.jpg')], check=True)
subprocess.run([MAGICK, str(OUTPUT / 'cover-a5.png'), '-resize', '740x1050',
                str(OUTPUT / 'preview.png')], check=True)
manifest = {
    'format': 'A5 front-cover sample', 'trim_mm': [148, 210], 'render_dpi': 400,
    'title': '不正经拳论', 'subtitle': '内家拳研习心得', 'author': '风茂 著',
    'imprint': '不正经拳社 出品', 'font': 'Source Han Serif SC',
    'colors': {'paper': '#F7F4ED', 'type': '#303731', 'phoenix': '#8F3D32'},
    'emblem': 'content/img/phoenix-logo-refined.pdf', 'pdf_raster_images': 0,
    'text_checked': True, 'no_missing_glyphs_or_overflow': True,
    'source': str(source.relative_to(ROOT)),
    'scope': 'A5 publication cover source in the repository root covers/ directory.',
    'sha256': {p.name: hashlib.sha256(p.read_bytes()).hexdigest()
               for p in [source, pdf, OUTPUT / 'cover-a5.png', OUTPUT / 'cover-a5.jpg']},
}
(OUTPUT / 'manifest.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + '\n')
print('A5 publication-cover sample built; all text checked; PDF is vector-only.')
