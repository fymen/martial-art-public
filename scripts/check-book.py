"""Publication quality gates. Run through calibre-debug for its fontTools.

Source, environment and artifact checks deliberately operate on real book files.
"""
import argparse
from html import unescape
import csv
import hashlib
from io import BytesIO
import json
import os
from pathlib import Path
import posixpath
import re
import shutil
import subprocess
import sys
from urllib.parse import unquote, urlsplit
import xml.etree.ElementTree as ET
from zipfile import ZipFile
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / 'build/quality'


def require(condition, message):
    if not condition:
        raise ValueError(message)


def output(*args):
    return subprocess.check_output(args, cwd=ROOT, text=True)


def sources():
    tracked = set(output('git', 'ls-files', '-z').strip('\0').split('\0'))
    rows = list(csv.DictReader((ROOT / 'LICENSE-SCOPE.csv').open()))
    indexed = [r['path'] for r in rows]
    require(len(indexed) == len(set(indexed)), 'Duplicate license scope entries')
    require(tracked == set(indexed), f'License index mismatch: {tracked ^ set(indexed)}')
    assets = {p for p in tracked if p.startswith('content/img/')}
    ledger = set(re.findall(r'=([^=\n]+)=', (ROOT / 'ASSETS.org').read_text()))
    require(assets <= ledger, f'Assets missing from ledger: {assets - ledger}')
    # The v1.0 source restores the user's original network images. Verify the
    # declared bytes and third-party exclusion instead of the retired AI policy.
    history = json.loads((ROOT / 'provenance/ai-replacements-2026-12-05.json').read_text())
    require(history['status'] == 'withdrawn_before_v1.0_originals_restored',
            'AI replacement provenance must record withdrawal')
    scopes = {row['path']: row['license_or_scope'] for row in rows}
    for entry in history['assets']:
        require(not (ROOT / entry['file']).exists(), f'Withdrawn AI image remains: {entry["file"]}')
        restored = entry['restored_file']
        require(restored in assets, f'Restored original missing from source: {restored}')
        require(hashlib.sha256((ROOT / restored).read_bytes()).hexdigest() == entry['restored_sha256'],
                f'Restored original bytes changed: {restored}')
        require(scopes[restored] == 'Third-party; excluded from author licenses',
                f'Network image must remain outside author licenses: {restored}')
    for p in tracked:
        require(not p.startswith(('reports/', '.aws/', '.codex/', '.agent-shell/')), f'Private path: {p}')
        path = ROOT / p
        require(path.exists(), f'Missing tracked file: {p}')
        if path.is_symlink():
            require(path.resolve().is_relative_to(ROOT), f'External symlink: {p}')
    # Check only book source Org files; documentation may mention historical paths.
    orgs = [ROOT / p for p in tracked if p.endswith('.org') and
            (p.startswith('chapters/') or '/' not in p and p not in
             {'ASSETS.org', 'BUILDING.org', 'CONTRIBUTING.org', 'VALIDATION.org'})]
    ids = set()
    links = []
    for path in orgs:
        text = path.read_text()
        ids.update(re.findall(r'^:(?:CUSTOM_ID|ID):\s*(\S+)', text, re.M))
        links += [(path.name, x) for x in re.findall(r'\[\[id:([^\]]+)\]', text)]
        for ref in re.findall(r'\[\[file:([^\]]+)\]', text):
            require((path.parent / ref.split('::')[0]).exists(), f'{path.name}: missing {ref}')
        for ref in re.findall(r'^#\+INCLUDE:\s*"?([^"\n]+?)"?\s*$', text, re.I | re.M):
            require((path.parent / ref).exists(), f'{path.name}: missing include {ref}')
        for ref in re.findall(r'\\includegraphics(?:\[[^\]]*\])?\{([^}]+)\}', text):
            p = ROOT / ref
            require(p.exists() or p.suffix == '.pdf' and p.with_suffix('.svg').exists(),
                    f'{path.name}: missing LaTeX image {ref}')
    for name, ref in links:
        require(ref in ids, f'{name}: unresolved id:{ref}')
    return {'tracked_files': len(tracked), 'assets': len(assets), 'internal_links': len(links)}


def environment():
    for command in ('emacs', 'xelatex', 'calibre-debug', 'ebook-convert',
                    'pdfinfo', 'pdffonts', 'pdftotext', 'fc-match'):
        require(shutil.which(command), f'Missing tool: {command}')
    require(shutil.which('magick') or shutil.which('convert'), 'ImageMagick 6 or 7 required')
    require(output('kpsewhich', 'ctexbook.cls').strip(), 'TeX installation lacks ctexbook.cls')
    fonts = []
    for family, style in [('Source Han Serif SC', 'Regular'), ('Source Han Serif SC', 'Bold'),
                          ('Source Han Sans SC', 'Regular'), ('Source Han Sans SC', 'Bold'),
                          ('LXGW WenKai', 'Regular'), ('LXGW WenKai Medium', 'Medium'),
                          ('TeX Gyre Pagella', 'Regular')]:
        result = output('fc-match', '-f', '%{family}\n%{style}\n%{file}\n%{index}\n',
                        family + ':style=' + style).splitlines()
        require(family in result[0].split(','), f'Font fallback: {family} -> {result[0]}')
        require(style in result[1].split(','), f'Wrong style for {family}: {result[1]}')
        fonts.append({'family': family, 'style': style, 'file': Path(result[2]).name})
    if os.environ.get('BOOK_FONT_DIRS'):
        require(os.environ.get('TZ') == 'UTC', 'Locked environment must use UTC')
        require(os.environ.get('LC_ALL') == 'C.UTF-8', 'Locked environment must use C.UTF-8')
        allowed = [Path(p).resolve() for p in os.environ['BOOK_FONT_DIRS'].split(':')]
        # Nix font packages can link individual files to another locked output.
        allowed_files = {font.resolve() for directory in allowed
                         for font in directory.rglob('*') if font.is_file()}
        for filename in output('fc-list', '-f', '%{file}\n').splitlines():
            require(Path(filename).resolve() in allowed_files,
                    f'Font outside locked environment: {Path(filename).name}')
    import PIL
    import fontTools
    from qt.core import qVersion
    versions = {
        'emacs': output('emacs', '--version').splitlines()[0],
        'org': output('emacs', '--batch', '-Q', '--eval',
                      "(progn (require 'org) (princ (org-version)))").strip(),
        'tex': output('xelatex', '--version').splitlines()[0],
        'calibre': output('calibre-debug', '--version').strip(),
        'calibre_python': sys.version.split()[0], 'fontTools': fontTools.__version__,
        'Pillow': PIL.__version__, 'Qt': qVersion(),
        'java': subprocess.run(['java', '-version'], capture_output=True, text=True,
                               check=True).stderr.splitlines()[0],
    }
    return {'fonts': fonts, 'versions': versions,
            'font_sources_isolated': bool(os.environ.get('BOOK_FONT_DIRS')),
            'locale': os.environ.get('LC_ALL'), 'timezone': os.environ.get('TZ')}


def logs():
    paths = [ROOT / 'book.log', ROOT / 'phone.log', REPORT / 'epub-cover.log']
    paths += sorted((ROOT / 'covers').glob('*/*.log'))
    # Pass-1 stdout may contain references resolved by pass 2. Inspect final TeX
    # logs only, not duplicated stdout captures named build-N/*-passN.log.
    paths = [p for p in paths if not re.search(r'(?:build-\d|pass\d)\.log$', p.name)]
    warnings = []
    for path in paths:
        require(path.is_file(), f'Missing final compilation log: {path.relative_to(ROOT)}')
        text = path.read_text(errors='replace')
        bad = re.search(r'Missing character:|(?:LaTeX|Package \S+) (?:Error|Warning):[^\n]*(?:undefined|not found)|'
                        r'There were undefined references|(?:Hyper reference|Reference) [^\n]*undefined|'
                        r'^! |Emergency stop', text, re.M)
        require(not bad, f'{path.relative_to(ROOT)}: {bad.group(0) if bad else ""}')
        # Tiny TeX rounding overflow <= 1pt is reported; larger overflow fails.
        for kind, amount in re.findall(r'Overfull \\([hv]box) \(([\d.]+)pt too (?:wide|high)\)', text):
            require(float(amount) <= 1, f'{path.relative_to(ROOT)}: {kind} overflow {amount}pt')
            warnings.append(f'{path.relative_to(ROOT)}: {kind} overflow {amount}pt')
        # This book historically uses the upright CJK face for slanted headers.
        # Permit only that known substitution, not arbitrary missing font shapes.
        shapes = re.findall(r"LaTeX Font Warning: Font shape `([^']+)' undefined", text)
        for shape in shapes:
            require(re.fullmatch(r'TU/SourceHanSerifSC\(\d+\)/m/sl', shape),
                    f'{path.relative_to(ROOT)}: unexpected font substitution {shape}')
        warnings += [f'{path.relative_to(ROOT)}: {line}' for line in text.splitlines()
                     if 'Warning:' in line]
    return {'final_logs': len(paths), 'nonfatal_warnings': warnings}


def pdfs():
    results = []
    for filename, size in [('phone.pdf', (90, 160)), ('book.pdf', (148, 210))]:
        path = ROOT / filename
        require(path.is_file(), f'Missing {filename}')
        info = output('pdfinfo', '-f', '1', '-l', '99999', filename)
        pages = int(re.search(r'Pages:\s+(\d+)', info).group(1))
        require(pages > 0, f'Empty {filename}')
        dimensions = re.findall(r'(?:Page\s+\d+ size:|Page size:)\s+([\d.]+) x ([\d.]+)', info)
        require(len(dimensions) == pages, f'{filename}: did not inspect every page size')
        for w, h in dimensions:
            require(abs(float(w) - size[0] * 72 / 25.4) < .15 and
                    abs(float(h) - size[1] * 72 / 25.4) < .15, f'{filename}: unexpected page size {w}x{h}')
        fonts = output('pdffonts', filename).splitlines()[2:]
        require(fonts, f'{filename}: no text fonts')
        for line in fonts:
            # trailing columns: emb sub uni object ID
            require(line.split()[-5] == 'yes', f'{filename}: unembedded font: {line}')
        text = output('pdftotext', '-layout', filename, '-')
        plain = re.sub(r'\s+', '', text)
        for phrase in ('不正经拳论', '版权与使用', '形意拳', '参考资料'):
            require(phrase in plain, f'{filename}: missing extractable text {phrase}')
        require('??' not in text, f'{filename}: unresolved printed reference')
        require('\ufffd' not in text, f'{filename}: replacement character in extracted text')
        results.append({'file': filename, 'pages': pages, 'size_mm': size, 'fonts_embedded': len(fonts)})
    return results


def epub():
    with ZipFile(ROOT / '不正经拳论.epub') as z:
        require(z.testzip() is None, 'EPUB ZIP corruption')
        names = set(z.namelist())
        require(z.read('mimetype') == b'application/epub+zip', 'Wrong EPUB mimetype')
        container = ET.fromstring(z.read('META-INF/container.xml'))
        opf = next(e.attrib['full-path'] for e in container.iter() if e.tag.endswith('rootfile'))
        tree = ET.fromstring(z.read(opf))
        items = [e for e in tree.iter() if e.tag.endswith('}item')]
        for item in items:
            target = posixpath.normpath(posixpath.join(posixpath.dirname(opf), unquote(item.attrib['href'])))
            require(target in names, f'Missing OPF resource {target}')
        # Every local XHTML/CSS reference must resolve; EPUBCheck additionally
        # validates fragments, semantics, content models and accessibility rules.
        for name in names:
            if not name.endswith(('.html', '.xhtml', '.css')):
                continue
            data = z.read(name).decode()
            for ref in re.findall(r'(?:href|src)=[\"\']([^\"\']+)|url\([\"\']?([^\)\"\']+)', data):
                link = next(x for x in ref if x)
                parsed = urlsplit(link)
                if parsed.scheme or parsed.netloc or not parsed.path:
                    continue
                target = posixpath.normpath(posixpath.join(posixpath.dirname(name), unquote(parsed.path)))
                require(target in names, f'{name}: missing EPUB reference {link}')
        license_pages = [n for n in names if n.endswith(('.html', '.xhtml')) and
                         b'SIL OPEN FONT LICENSE' in z.read(n) and b'Adobe' in z.read(n)]
        require(license_pages, 'EPUB lacks readable font copyright / OFL')
        license_text = (ROOT / 'licenses/SourceHanSerif-OFL.txt').read_text()
        normalize = lambda text: re.sub(r'\s+', '', unescape(re.sub(r'<[^>]+>', '', text)))
        require(any(normalize(license_text) in normalize(z.read(n).decode()) for n in license_pages),
                'EPUB readable font license is incomplete')
        require(b'CC BY-NC-SA 4.0' in z.read(opf), 'EPUB lacks content license metadata')
        fonts = [n for n in names if n.endswith('.otf')]
        require(len(fonts) == 2, 'EPUB must carry two licensed font subsets')
        for name in fonts:
            font = TTFont(BytesIO(z.read(name)))
            for n in font['name'].names:
                if n.nameID in (1, 3, 4, 6, 16, 17, 18):
                    require('Source' not in n.toUnicode(), f'{name}: reserved internal name')
            require(font['name'].getDebugName(1) == 'Martial Book Serif', f'{name}: wrong family')
            require(any('Adobe' in n.toUnicode() for n in font['name'].names if n.nameID == 0),
                    f'{name}: missing original copyright')
            require((font['name'].getDebugName(13) or '').strip() == license_text.strip(), f'{name}: incomplete OFL metadata')
            require('openfontlicense.org' in (font['name'].getDebugName(14) or ''), f'{name}: missing OFL URL')
            if 'CFF ' in font:
                cff = font['CFF '].cff
                require(all('Source' not in n for n in cff.fontNames), f'{name}: reserved CFF name')
                for top in cff.topDictIndex:
                    require('Source' not in top.FamilyName + top.FullName, f'{name}: reserved CFF family')
    return {'zip_entries': len(names), 'manifest_resources': len(items), 'licensed_fonts': fonts}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--sources', action='store_true')
    parser.add_argument('--environment', action='store_true')
    parser.add_argument('--artifacts', action='store_true')
    args = parser.parse_args([a for a in sys.argv[1:] if a != '--'])
    REPORT.mkdir(parents=True, exist_ok=True)
    result = {}
    if args.sources:
        result['sources'] = sources()
    if args.environment:
        result['environment'] = environment()
    if args.artifacts:
        result.update(logs=logs(), pdfs=pdfs(), epub=epub())
    require(result, 'Select --sources, --environment or --artifacts')
    name = 'artifacts' if args.artifacts else 'sources' if args.sources else 'environment'
    (REPORT / (name + '.json')).write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
