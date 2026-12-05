"""Build an A5 cover with two 75 mm flaps using the current cover artwork."""
import shutil
from pathlib import Path
import argparse
import hashlib
import json
import re
import subprocess

# ImageMagick 7 uses magick; Ubuntu 24.04 supplies ImageMagick 6 convert.
MAGICK = shutil.which('magick') or shutil.which('convert')
if not MAGICK:
    raise RuntimeError('ImageMagick 6 or 7 is required')

P = Path(__file__).resolve().parent
ROOT = P.parents[1]
OUT = P
parser = argparse.ArgumentParser()
parser.add_argument('--flap', type=float, default=75)
parser.add_argument('--spine', type=float, default=12)
args = parser.parse_args()
FLAP, SPINE = args.flap, args.spine
if FLAP < 65 or SPINE <= 0:
    parser.error('Flaps must be at least 65 mm; spine must be positive')
COPY = json.loads((P / 'copy.json').read_text())
SOURCES = {name: (ROOT / name).read_text() for name in ['frontmatter.org', 'backmatter.org']}
for panel in COPY.values():
    for paragraph in panel['paragraphs']:
        if not any(paragraph in text for text in SOURCES.values()):
            raise ValueError(f'Flap excerpt no longer matches the book: {paragraph}')


def tex_escape(text):
    return text.replace('&', r'\&').replace('%', r'\%').replace('_', r'\_')


def document(width, height, body):
    return r'''\documentclass[UTF8,fontset=none]{ctexbook}
\usepackage[papersize={WIDTHmm,HEIGHTmm},margin=0mm]{geometry}
\usepackage{xcolor,graphicx,tikz,ragged2e}
\setCJKmainfont{Source Han Serif SC}
\definecolor{paper}{HTML}{F7F4ED}
\definecolor{ink}{HTML}{303731}
\definecolor{accent}{HTML}{8F3D32}
\definecolor{muted}{HTML}{77746D}
\pagecolor{paper}\color{ink}\pagestyle{empty}
\begin{document}\noindent
\begin{tikzpicture}[remember picture,overlay,x=1mm,y=-1mm]
\begin{scope}[shift={(current page.north west)}]
BODY
\end{scope}\end{tikzpicture}\null
\end{document}
'''.replace('WIDTH', str(width)).replace('HEIGHT', str(height)).replace('BODY', body)


def node(x, y, text, size=10, leading=18, width=None, color='ink'):
    options = 'anchor=north west,inner sep=0pt,outer sep=0pt'
    if width:
        options += f',text width={width}mm,align=left'
    return (f'\\node[{options},text={color}] at ({x},{y}) '
            f'{{\\fontsize{{{size}}}{{{leading}}}\\selectfont {text}}};\n')


def image(x, y, width, file):
    relative = Path(file).relative_to(ROOT)
    return (f'\\node[anchor=north west,inner sep=0pt,outer sep=0pt] at ({x},{y}) '
            f'{{\\includegraphics[width={width}mm]{{{relative.as_posix()}}}}};\n')


def build(name, source, width, height, required=(), raster=True):
    tex = OUT / f'{name}.tex'
    tex.write_text(source)
    for turn in (1, 2):
        with (OUT / f'{name}-pass{turn}.log').open('w') as log:
            subprocess.run(['xelatex', '-interaction=nonstopmode', '-halt-on-error',
                            f'-output-directory={OUT}', str(tex)], cwd=ROOT,
                           stdout=log, stderr=subprocess.STDOUT, check=True)
    pdf = OUT / f'{name}.pdf'
    log = (OUT / f'{name}.log').read_text()
    for warning in ['Missing character:', 'Overfull \\hbox', 'Overfull \\vbox']:
        if warning in log:
            raise ValueError((name, warning))
    info = subprocess.check_output(['pdfinfo', str(pdf)], text=True)
    assert re.search(r'Pages:\s+1\b', info), name
    dims = list(map(float, re.search(r'Page size:\s+([\d.]+) x ([\d.]+)', info).groups()))
    assert abs(dims[0] - width * 72 / 25.4) < .1 and abs(dims[1] - height * 72 / 25.4) < .1
    text = subprocess.check_output(['pdftotext', str(pdf), '-'], text=True)
    plain = re.sub(r'\s+', '', text)
    for term in required:
        assert re.sub(r'\s+', '', term) in plain, (name, term)
    fonts = subprocess.check_output(['pdffonts', str(pdf)], text=True)
    assert all(re.search(r'\s+yes\s+yes\s+yes\s+', line) for line in fonts.splitlines()[2:]), fonts
    if raster:
        subprocess.run(['pdftoppm', '-f', '1', '-l', '1', '-singlefile', '-r', '300',
                        '-png', str(pdf), str(OUT / name)], check=True)
        subprocess.run([MAGICK, str(OUT / f'{name}.png'), '-resize', '2000x1200',
                        str(OUT / f'{name}-preview.png')], check=True)
    return {'size_mm': [width, height], 'pages': 1, 'text_checked': True,
            'fonts_embedded': True, 'no_missing_or_overfull': True,
            'sha256': hashlib.sha256(pdf.read_bytes()).hexdigest()}


reports = {}
# Recompile the latest native sources into this independent edition; do not use stale PDFs.
front = ROOT / 'covers/book-publication-v1/cover-a5.tex'
back = ROOT / 'covers/book-publication-wrap-v1/back-cover.tex'
spine = ROOT / 'covers/book-publication-wrap-v1/spine.tex'
reports['front-cover'] = build('front-cover', front.read_text(), 148, 210, ['不正经拳论'], False)
reports['back-cover'] = build('back-cover', back.read_text(), 148, 210, ['求其放心而已矣'], False)
spine_source = spine.read_text()
if SPINE != 12:
    spine_source = spine_source.replace('12.0mm', f'{SPINE}mm')
    spine_source = re.sub(r'at \(5\.86,', f'at ({SPINE / 2 - .14},', spine_source)
    spine_source = re.sub(r'at \(6\.0,', f'at ({SPINE / 2},', spine_source)
reports['spine'] = build('spine', spine_source, SPINE, 210, ['不正经拳论', '风茂'], False)

for side in ('front', 'back'):
    copy = COPY[side]
    body = node(12, 22, tex_escape(copy['subtitle']), 9, 14, color='muted')
    body += r'\draw[accent,line width=.6pt] (12,33) -- (23,33);' + '\n'
    body += node(12, 41, tex_escape(copy['title']), 12 if side == 'front' else 17, 20, FLAP - 24)
    paragraphs = '\n\n'.join(map(tex_escape, copy['paragraphs']))
    body += node(12, 62, r'\RaggedRight\setlength{\parindent}{0pt}\setlength{\parskip}{3mm}'
                 + paragraphs + r'\par', 10, 17, FLAP - 24)
    if side == 'front':
        body += node(12, 184, copy['footer'], 7.5, 11, color='muted')
    else:
        body += node(12, 143, copy['footer'], 7, 10, color='muted')
        body += r'\draw[muted!35,line width=.3pt] (12,151) -- (' + str(FLAP - 12) + ',151);\n'
        body += image((FLAP - 36) / 2, 155, 36, ROOT / copy['wechat_qr'])
    reports[f'{side}-flap'] = build(f'{side}-flap', document(FLAP, 210, body), FLAP, 210,
                                   [copy['title'], *copy['paragraphs']])

WIDTH = 296 + SPINE + 2 * FLAP
panels = [('back-flap', FLAP, '后勒口'), ('back-cover', 148, '封底'),
          ('spine', SPINE, '书脊（示意）'), ('front-cover', 148, '正封面'),
          ('front-flap', FLAP, '前勒口')]
body, x = '', 0
for name, width, label in panels:
    body += image(x, 0, width, OUT / f'{name}.pdf')
    x += width
required = [COPY['front']['title'], COPY['back']['title'], '不正经拳论']
reports['cover-flaps'] = build('cover-flaps', document(WIDTH, 210, body), WIDTH, 210, required)

proof, x = '', 10
for name, width, label in panels:
    proof += image(x, 18, width, OUT / f'{name}.pdf')
    proof += node(x + 1, 6, label, 7, 10, color='muted')
    proof += f'\\draw[muted!60,dashed,line width=.3pt] ({x},16) -- ({x},231);\n'
    x += width
proof += f'\\draw[muted!60,dashed,line width=.3pt] ({x},16) -- ({x},231);\n'
proof += node(10, 235, f'A5 · 双勒口各 {FLAP:g} mm · 书脊 {SPINE:g} mm 为示意 · 虚线为折线或裁切边 · 本稿无出血', 7, 10, color='muted')
reports['layout-proof'] = build('layout-proof', document(WIDTH + 20, 248, proof), WIDTH + 20, 248,
                                 ['后勒口', '前勒口', '本稿无出血'])
manifest = {
    'format': 'A5 double-flap paperback', 'trim_mm': [148, 210], 'flap_width_mm': FLAP,
    'spine_width_mm': SPINE, 'spine_status': 'Provisional; confirm with printer after final pagination and paper choice',
    'spread_mm': [WIDTH, 210], 'bleed_mm': 0, 'production_status': 'Design proof; printer dieline required for production',
    'panel_order_left_to_right': [p[0] for p in panels],
    'style': {'paper': '#F7F4ED', 'ink': '#303731', 'accent': '#8F3D32', 'font': 'Source Han Serif SC'},
    'copy': COPY, 'copy_verification': 'Every paragraph is an exact excerpt from current book sources',
    'wechat_qr': 'content/img/id_wechat.jpg', 'wechat_qr_handling': 'Original image embedded without cropping or redrawing',
    'source_sha256': {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest()
                      for p in [front, back, spine, ROOT / 'frontmatter.org', ROOT / 'backmatter.org', ROOT / COPY['back']['wechat_qr']]},
    'outputs': reports,
}
(OUT / 'manifest.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + '\n')
print(f'Built double-flap cover: {WIDTH:g} × 210 mm; flaps {FLAP:g} mm each.')
