# 不正经拳论

《不正经拳论》原版书稿、插图与 PDF／EPUB 及书籍封面的出版源码。

## 源文件

- [main.org](main.org)：正文入口，依次包含 [chapters/](chapters/) 下的七章。
- [book.org](book.org)、[phone.org](phone.org)、[epub.org](epub.org)：A5 PDF、手机 PDF 和 EPUB 入口。
- `head.org`、`frontmatter.org`、`backmatter.org`：公共排版、前言与附页。
- [content/img/](content/img/)、[covers/](covers/)、[scripts/](scripts/)：插图、封面与构建工具。

## 构建

本机与 CI 使用同一套锁定的原生 devenv 工具链（GNU/Linux x86_64）。安装 Nix 和固定的 devenv 2.4.0，详见 [BUILDING.org](BUILDING.org)。

```sh
devenv shell -- make check   # 两版 PDF、EPUB、全部封面及质量检查
devenv shell -- make pdf     # 仅两版 PDF
devenv shell -- make epub    # 仅 EPUB
devenv shell -- make covers  # 封面、封底、书脊和展开图
```

[CI](.github/workflows/book-quality.yml) 在每次 push／PR 和手动触发时构建全部书本与封面，检查字体、引用、版面和 EPUB 规范，并保存质量报告。范围与局限见 [BUILDING.org](BUILDING.org)。

封面为设计校样，正式印刷前须确认纸张、装订、出血与刀模。

## 许可

作者有权许可的书稿与插图采用 **CC BY-NC-SA 4.0**；构建代码、排版模板和配置采用 **Apache-2.0**，按用途分别适用。引文、古书图版、平台图形和字体等第三方材料保留各自权利。

详见 [LICENSE](LICENSE)、[逐文件许可范围](LICENSE-SCOPE.csv) 和 [素材声明](ASSETS.org)。贡献方式见 [CONTRIBUTING.org](CONTRIBUTING.org)。
