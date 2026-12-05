# 默认构建两个 PDF 和 EPUB；发布版按需生成。
.DEFAULT_GOAL := all

PDF_FILES := phone.pdf book.pdf
EPUB_FILE := 不正经拳论.epub
RELEASE_PDFS := 不正经拳论-手机版.pdf 不正经拳论-电脑版.pdf

# 三个入口共享这些正文、排版和插图。
# 采用目录级依赖：章节、公共排版及共享图片更新均会触发重建。
# find 不跟随 chapters/img 链接；图片路径中的空格转义后交给 Make。
PYTHON ?= python3
BOOK_SOURCES := head.org frontmatter.org main.org backmatter.org $(shell find chapters -type f -name '*.org' -print | sed 's/ /\\ /g')
BOOK_IMAGES := $(shell find content/img -type f \( -iname '*.png' -o -iname '*.jpg' -o -iname '*.jpeg' -o -iname '*.svg' -o -iname '*.pdf' \) -print | sed 's/ /\\ /g')
VECTOR_SOURCES := $(wildcard content/img/*.svg)
VECTOR_PDFS := $(VECTOR_SOURCES:.svg=.pdf)
COVER_PDF := ./covers/book-publication-v1/cover-a5.pdf
COVER_SOURCE_DIR := covers/book-publication-v1
WRAP_SOURCE_DIR := covers/book-publication-wrap-v1
BOOK_INPUTS := $(BOOK_SOURCES) $(BOOK_IMAGES) $(VECTOR_PDFS) scripts/vector-illustrations.el
EPUB_TOOLS := scripts/export-epub.el scripts/prepare-epub.py epub.css licenses/SourceHanSerif-OFL.txt
PHOENIX_PDF := content/img/phoenix-logo-refined.pdf

WRAP_OUTPUT_DIR := ./covers/book-publication-wrap-v1
WRAP_OUTPUTS := $(addprefix $(WRAP_OUTPUT_DIR)/,back-cover.pdf back-cover.png back-cover-preview.png spine.pdf spine.png spine-preview.png front-cover.pdf wraparound.pdf wraparound.png wraparound-preview.png layout-proof.pdf layout-proof.png layout-proof-preview.png manifest.json)
WRAP_SOURCES := $(WRAP_SOURCE_DIR)/build.py $(WRAP_SOURCE_DIR)/back-cover-copy.txt $(WRAP_SOURCE_DIR)/back-cover.tex $(WRAP_SOURCE_DIR)/spine.tex $(WRAP_SOURCE_DIR)/wraparound.tex $(WRAP_SOURCE_DIR)/layout-proof.tex chapters/03-xinfa.org

.PHONY: all pdf epub release clean check check-sources check-env
.PHONY: covers
.PHONY: covers-flaps
# Full quality gate; external EPUBCheck is mandatory, never skipped.
check: check-sources check-env pdf epub covers covers-flaps
	calibre-debug -e scripts/check-book.py -- --artifacts
	$(PYTHON) scripts/check-epub.py
check-sources:
	calibre-debug -e scripts/check-book.py -- --sources
check-env:
	calibre-debug -e scripts/check-book.py -- --environment

$(PDF_FILES) $(EPUB_FILE) $(COVER_PDF) $(VECTOR_PDFS): | check-env

all: pdf epub
pdf: $(PDF_FILES)
epub: $(EPUB_FILE)
covers: $(COVER_PDF) $(WRAP_OUTPUTS)
covers-flaps: $(PHOENIX_PDF)
	$(PYTHON) covers/book-publication-flaps-v1/build.py

$(COVER_PDF): $(COVER_SOURCE_DIR)/cover-a5.tex $(COVER_SOURCE_DIR)/build.py $(PHOENIX_PDF)
	$(PYTHON) $(COVER_SOURCE_DIR)/build.py

$(WRAP_OUTPUTS) &: $(WRAP_SOURCES) $(COVER_PDF) $(PHOENIX_PDF)
	$(PYTHON) $(WRAP_SOURCE_DIR)/build.py

# PDF 导出使用所有 SVG 的 PDF 伴随文件，包括封面凤凰标志。
# 只生成 PDF，保留正文可能直接使用的同名 JPEG 原图。
$(VECTOR_PDFS): %.pdf: %.svg scripts/render-vector-illustration.py
	calibre-debug -e scripts/render-vector-illustration.py -- $< --pdf-only

$(EPUB_FILE): epub.org phone.org book.org $(BOOK_INPUTS) $(EPUB_TOOLS) Makefile
	@set -eu; \
	mkdir -p build/quality; \
	epub_build_dir=$$(mktemp -d /tmp/martial-art-epub.XXXXXX); \
	echo "EPUB build directory: $$epub_build_dir"; \
	emacs --batch -Q --script scripts/export-epub.el "$$epub_build_dir"; \
	CALIBRE_CONFIG_DIRECTORY="$$epub_build_dir/calibre" calibre-debug -e scripts/prepare-epub.py -- "$$epub_build_dir"; \
	if ! xelatex -interaction=nonstopmode -halt-on-error -output-directory="$$epub_build_dir" "$$epub_build_dir/cover.tex" > "$$epub_build_dir/cover-build.log" 2>&1; then cat "$$epub_build_dir/cover-build.log"; exit 1; fi; \
	cp "$$epub_build_dir/cover.log" build/quality/epub-cover.log; \
	cp "$$epub_build_dir/font-sources.json" build/quality/font-sources.json; \
	pdftoppm -f 1 -l 1 -singlefile -scale-to 1600 -png "$$epub_build_dir/cover.pdf" "$$epub_build_dir/cover"; \
	CALIBRE_CONFIG_DIRECTORY="$$epub_build_dir/calibre" ebook-convert "$$epub_build_dir/book.html" "$@" \
		--epub-version 3 --input-encoding utf-8 --language zh-CN \
		--title '不正经拳论：内家拳研习心得' --authors '风茂' \
		--comments 'Author-owned content: CC BY-NC-SA 4.0; third-party materials excluded; fonts: OFL-1.1' \
		--cover "$$epub_build_dir/cover.png" --preserve-cover-aspect-ratio \
		--allow-local-files-outside-root --output-profile tablet \
		--epub-max-image-size 1200x1200 --extra-css epub.css \
		--disable-font-rescaling --chapter '//h:h1' --chapter-mark pagebreak \
		--level1-toc '//h:h1[not(ancestor::*[@id="footnotes"])]' \
		--level2-toc '//h:h2[not(ancestor::*[@id="footnotes"])]' \
		--level3-toc '//h:h3[not(ancestor::*[@id="footnotes"])]' \
		--no-chapters-in-toc --use-auto-toc --epub-inline-toc --toc-title '目录'

# $< 始终是对应入口（phone.org 或 book.org）。
$(PDF_FILES): %.pdf: %.org $(BOOK_INPUTS) Makefile
	emacs --batch -Q \
		--load scripts/vector-illustrations.el \
		--eval "(require 'ox-latex)" \
		--eval "(setq org-latex-remove-logfiles nil)" \
		--eval "(add-to-list 'org-latex-classes '(\"ctexbook\" \"\\\\documentclass[UTF8]{ctexbook}\" (\"\\\\chapter{%s}\" . \"\\\\chapter*{%s}\") (\"\\\\section{%s}\" . \"\\\\section*{%s}\") (\"\\\\subsection{%s}\" . \"\\\\subsection*{%s}\") (\"\\\\subsubsection{%s}\" . \"\\\\subsubsection*{%s}\") (\"\\\\paragraph{%s}\" . \"\\\\paragraph{%s}\")))" \
		--eval "(setq org-latex-pdf-process '(\"xelatex -interaction nonstopmode -halt-on-error -output-directory %o %f\" \"xelatex -interaction nonstopmode -halt-on-error -output-directory %o %f\"))" \
		$< -f org-latex-export-to-pdf

# The publication-cover artwork is specific to the A5 desktop edition.
book.pdf: $(COVER_PDF)

# 保留构建产物，发布版只在对应 PDF 更新后复制。
不正经拳论-手机版.pdf: phone.pdf
	cp "$<" "$@"

不正经拳论-电脑版.pdf: book.pdf
	cp "$<" "$@"

release: $(RELEASE_PDFS) $(EPUB_FILE)
clean:
	rm -f *.tex *.aux *.log *.out *.toc *.pdf *~
