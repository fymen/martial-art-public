"""Render an SVG to vector PDF and a high-resolution JPEG fallback.

Run with calibre-debug -e scripts/render-vector-illustration.py -- INPUT.svg.
Add --pdf-only to preserve any existing JPEG companion during book builds.
"""
import shutil
from pathlib import Path
import argparse
import subprocess
import sys
from qt.core import QApplication, QSvgRenderer, QPdfWriter, QPainter, QPageSize, QPageLayout, QSizeF, QRectF, QMarginsF

# ImageMagick 7 uses magick; Ubuntu 24.04 supplies ImageMagick 6 convert.
MAGICK = shutil.which('magick') or shutil.which('convert')
if not MAGICK:
    raise RuntimeError('ImageMagick 6 or 7 is required')

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('source', type=Path)
parser.add_argument('--pdf-only', action='store_true')
args = parser.parse_args([x for x in sys.argv[1:] if x != '--'])
source = args.source.resolve()
# SVG text needs Qt's font database, even when rendering without a desktop.
app = QApplication.instance() or QApplication(['render-vector-illustration', '-platform', 'offscreen'])
renderer = QSvgRenderer(str(source))
if not renderer.isValid():
    raise ValueError(f'Invalid SVG: {source.name}')
size = renderer.viewBoxF().size()
writer = QPdfWriter(str(source.with_suffix('.pdf')))
writer.setResolution(72)
writer.setPageSize(QPageSize(QSizeF(size.width(), size.height()), QPageSize.Unit.Point))
writer.setPageMargins(QMarginsF(0, 0, 0, 0), QPageLayout.Unit.Point)
writer.setTitle(source.stem)
painter = QPainter(writer)
if not painter.isActive():
    raise RuntimeError('Could not open vector PDF painter')
renderer.render(painter, QRectF(0, 0, size.width(), size.height()))
painter.end()
del writer
if not args.pdf_only:
    subprocess.run([MAGICK, '-background', 'white', str(source), '-resize', '2400x2400',
                    '-alpha', 'off', '-quality', '95', str(source.with_suffix('.jpg'))], check=True)
print(f'Rendered {source.stem}: vector PDF'
      + ('' if args.pdf_only else ' and 2400px JPEG fallback'))
