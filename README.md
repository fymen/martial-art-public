# 不正经拳论

公开仓库：[fymen/martial-art-public](https://github.com/fymen/martial-art-public)（PUBLIC，默认分支 `main`）。

本仓库仅管理原版书稿，以及生成整书和书籍封面的必要源码与素材。

## 正文与素材

- `main.org`：正文唯一入口，按顺序包含 `chapters/` 下的七章。
- `chapters/*.org`：实际编辑的章节正文。
- `head.org`、`frontmatter.org`、`backmatter.org`：公共排版和附页。
- `book.org`、`phone.org`、`epub.org`：A5 PDF、手机 PDF、EPUB 入口，均使用 `main.org`。
- `content/img/`：正文和封面实际需要的原图与 SVG；`chapters/img` 为仓库内相对链接。
- `covers/`：书籍正封、封底、书脊、展开图和双勒口的源码与文案。
- `scripts/`：整书导出、字体子集和 SVG 转 PDF 工具。

不再维护多语言版本。旧稿、未完成文章、公众号、视频和宣传物料不在本仓库管理。

## 构建

需要 Emacs Org、XeLaTeX（含 ctex）、Calibre、Poppler、ImageMagick，以及思源宋体 SC（Source Han Serif SC）、思源黑体 SC（Source Han Sans SC）和霞鹜文楷（LXGW WenKai，包括 Medium）。EPUB 脚本使用 Calibre 自带的 Python、fontTools 和 Pillow。

```sh
make pdf          # phone.pdf 与 book.pdf
make epub         # 不正经拳论.epub
make covers       # 正封、封底、书脊和展开图
make covers-flaps # 双勒口封面
make release      # 复制发布命名的 PDF，并生成 EPUB
```

`make` 默认构建两版 PDF 和 EPUB。Makefile 跟踪章节、公共排版和共享图片；SVG 配套 PDF 自动生成，不覆盖同名 JPEG。完全重建时使用 `make -B phone.pdf book.pdf`。

PDF、EPUB、封面预览、日志和中间文件只在本地生成，不纳入 Git。手写封面 TeX、勒口 `copy.json` 和实际引用的原图必须纳入 Git。`make clean` 会删除根目录 PDF 等产物。

封面当前为设计校样。12 mm 书脊为示意，正式印制前应确认纸张、装订、出血和勒口刀模。

## 独立仓库

- `martial_art_media`：公众号文章和封面、配音、分镜、视频、宣传物料及对应制作技能。
- `martial_art_archive`：旧单篇稿、未完成文章、旧图、页面截图及历史资料。

两仓库已在本地同级建立，未配置远程。本仓库构建不读取它们。运营仓库保留带 commit 和逐文件哈希的书稿快照，旧工程读取其内部快照；后续同步需明确记录来源版本，不能把快照当作当前原稿。

## 许可与公开快照

本公开快照包含已授权的完整原版书稿与出版工具。作者有权许可的内容采用 CC BY-NC-SA 4.0；构建代码、排版模板与配置采用 Apache-2.0，按用途分区适用。引文、古书图版、平台图形与字体保留各自权利。

详细范围见 [LICENSE](LICENSE)、[逐文件范围](LICENSE-SCOPE.csv)、[素材声明](ASSETS.org)、[构建与发布](BUILDING.org)、[贡献说明](CONTRIBUTING.org) 与 [验证记录](VALIDATION.org)。本仓库是新建历史的独立快照，不包含原仓库历史及私有审查报告。
