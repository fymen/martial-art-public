"""Bundle HTML images and subset the installed Song font for EPUB.

Run with calibre-debug -e scripts/prepare-epub.py -- BUILD_DIRECTORY.
Uses Calibre's Python environment, including fontTools.
"""

from html import unescape
from pathlib import Path
import re
import shutil
import subprocess
import sys
import hashlib
import json

from fontTools import subset
from fontTools.ttLib import TTFont
from PIL import Image


def prepare(build):
    root = Path(__file__).resolve().parent.parent
    html_path = build / "book.html"
    document = html_path.read_text()
    images = build / "images"
    images.mkdir(exist_ok=True)
    copied = {}

    def bundle_image(match):
        source = (root / unescape(match.group(1))).resolve()
        if not source.is_file():
            raise FileNotFoundError(f"Missing book illustration: {source}")
        if source not in copied:
            # Org illustrations may have an extension that differs from their
            # bytes. Calibre derives the OPF media type from the bundled name.
            with Image.open(source) as image:
                image_format = image.format
                image.verify()
            extensions = {"JPEG": ".jpg", "PNG": ".png", "GIF": ".gif",
                          "WEBP": ".webp", "TIFF": ".tiff", "BMP": ".bmp"}
            if image_format not in extensions:
                raise ValueError(f"Unsupported illustration format {image_format}: {source}")
            suffix = extensions[image_format]
            if source.suffix.lower() != suffix:
                print(f"Image format: {source.name} -> {image_format} ({suffix})")
            name = f"image-{len(copied) + 1:03d}{suffix}"
            shutil.copyfile(source, images / name)
            copied[source] = name
        return 'src="images/' + copied[source] + '"'

    document = re.sub(r'src="([^"\n]+)"', bundle_image, document)
    characters = unescape(re.sub(r"<[^>]*>", "", document))
    license_text = (root / "licenses/SourceHanSerif-OFL.txt").read_text()
    # An EPUB carries extractable font resources. Treat these as distributed
    # modified fonts: retain copyright/OFL and avoid the reserved name Source.
    from html import escape
    (build / "font-license.html").write_text(
        '<!DOCTYPE html><html lang="en"><head><meta charset="utf-8" />'
        '<title>Font license</title></head><body><h1>Font license</h1><pre>'
        + escape(license_text) + '</pre></body></html>')
    document = document.replace('</body>',
        '<p><a href="font-license.html">字体版权及 SIL OFL 1.1 全文</a></p></body>')
    styles = []
    font_sources = []
    copyrights = set()
    for style, weight in [("Regular", 400), ("Bold", 700)]:
        result = subprocess.check_output(
            ["fc-match", "-f", "%{family}\n%{style}\n%{file}\n%{index}\n",
             f"Source Han Serif SC:style={style}"], text=True,
        ).splitlines()
        if "Source Han Serif SC" not in result[0].split(",") or style not in result[1].split(","):
            raise ValueError(f"Refusing font fallback for Source Han Serif SC {style}: {result[:2]}")
        font_path, font_index = result[2], int(result[3])
        font = TTFont(font_path, fontNumber=font_index)
        if not any("Adobe" in n.toUnicode() for n in font["name"].names if n.nameID == 0):
            raise ValueError("Source Han Serif input lacks expected Adobe copyright")
        copyrights.update(n.toUnicode() for n in font["name"].names if n.nameID == 0)
        font_sources.append({"file": Path(font_path).name, "index": font_index,
                             "sha256": hashlib.sha256(Path(font_path).read_bytes()).hexdigest(),
                             "version": font["name"].getDebugName(5), "style": style})
        missing = {c for c in characters if 0x3400 <= ord(c) <= 0x323AF
                   and not c.isspace() and ord(c) not in font.getBestCmap()}
        if missing:
            raise ValueError(f"Font lacks book characters: {''.join(sorted(missing))}")
        options = subset.Options()
        options.name_IDs = [0, 1, 2, 3, 4, 5, 6, 13, 14]
        subsetter = subset.Subsetter(options=options)
        subsetter.populate(text=characters)
        subsetter.subset(font)
        family = "Martial Book Serif"
        ps_name = f"MartialBookSerif-{style}"
        replacements = {1: family, 2: style, 3: ps_name + ";subset-20261205",
                        4: family + " " + style, 6: ps_name,
                        16: family, 17: style, 18: family + " " + style,
                        13: license_text, 14: "https://openfontlicense.org"}
        names = font["name"]
        names.names = [n for n in names.names if n.nameID not in replacements]
        for name_id, value in replacements.items():
            names.setName(value, name_id, 3, 1, 0x409)
        if "CFF " in font:
            cff = font["CFF "].cff
            cff.fontNames = [ps_name]
            for top in cff.topDictIndex:
                top.FamilyName = family
                top.FullName = family + " " + style
        filename = f"book-serif-{style.lower()}.otf"
        font.save(build / filename)
        font.close()
        styles.append(
            "@font-face {font-family: BookSerif; font-style: normal; "
            f"font-weight: {weight}; src: url('{filename}');}}"
        )
    styles.append("body {font-family: BookSerif, serif;}")
    license_page = build / "font-license.html"
    license_page.write_text(license_page.read_text().replace('<pre>',
        '<h2>Copyright notices from the actual input fonts</h2><p>'
        + escape('\n'.join(sorted(copyrights))) + '</p><pre>'))
    (build / "font-sources.json").write_text(json.dumps(font_sources, indent=2))
    document = document.replace("</head>", "<style>\n" + "\n".join(styles)
                                + "\n</style>\n</head>")
    html_path.write_text(document)
    print(f"Bundled {len(copied)} images and two subsetted Song fonts.")


if __name__ == "__main__":
    prepare(Path(sys.argv[1]).resolve())
