# 不正经拳论

<p align="center">
  <img src="docs/assets/cover-a5.png" alt="《不正经拳论》A5 封面：暖白底、墨色书名与红色凤凰，风茂著" width="220">
</p>

<p align="center"><strong>内家拳研习心得 · 风茂 著</strong></p>

从站着不动说起，聊聊拳谱里的道理，怎样落到自己身上。

**[访问官网](https://buzhengjingquanlun.com) · [阅读与下载 v1.0](https://github.com/fymen/martial-art-public/releases/tag/v1.0)**

[![构建检查](https://github.com/fymen/martial-art-public/actions/workflows/book-quality.yml/badge.svg)](https://github.com/fymen/martial-art-public/actions/workflows/book-quality.yml)

## 先选一本，慢慢看

| 版本 | 适合怎样读 |
| --- | --- |
| [手机&nbsp;PDF](https://github.com/fymen/martial-art-public/releases/download/v1.0/buzhengjing-quanlun-v1.0-phone.pdf) | 竖屏随手读；90 × 160 mm，固定版式。 |
| [A5&nbsp;PDF](https://github.com/fymen/martial-art-public/releases/download/v1.0/buzhengjing-quanlun-v1.0-a5.pdf) | 电脑或平板细读；148 × 210 mm，也便于按 A5 尺寸打印。 |
| [EPUB](https://github.com/fymen/martial-art-public/releases/download/v1.0/buzhengjing-quanlun-v1.0.epub) | 电子书阅读器或阅读 App；按屏幕重排，可调整字号。 |

以上均为 **v1.0 发布版**。完整文件、校验和与许可包见 [Releases](https://github.com/fymen/martial-art-public/releases/tag/v1.0)；分发成书时请一并保留其中的许可与素材声明。

## 这本书聊什么

以孙氏形意拳为起点，风茂把习拳体会与传统拳谱放在一起，从无极式、三体式谈到内劲、心法与呼吸，以“中”为纲，探讨身体的均衡与心意的自然。书中既有拳理辨析，也有江湖见闻和日常比喻，最后回到无极式习练中的具体疑问。

适合已有一些内家拳基础、想读懂拳谱的习练者，也欢迎对传统拳术与身心修养好奇的读者翻阅。内容侧重作者的拳理与心法体会；具体拳架、拳式的系统学习仍需明师指导与实践验证。阅读思路见[序言与导读](frontmatter.org)。

## 七章，从拳术到日常

1. **[形意拳](chapters/01-xingyi.org)** — 从无极式、太极式、三体式到劈拳，建立全书的基本脉络。
2. **[内劲今解](chapters/02-neijing.org)** — 从伸懒腰、夹豆花等日常体会，谈“一炁”与顺伸逆缩。
3. **[孙门心法](chapters/03-xinfa.org)** — 绳捆索绑、四正八柱、曲直相求，梳理形体与心意的关系。
4. **[呼吸之道](chapters/04-huxi.org)** — 讨论呼吸与行拳的关系，以及作者对调息、息调的理解。
5. **[拳术境界](chapters/05-jingjie.org)** — 围绕松沉空无、松紧刚柔动静，记录进阶中的体会。
6. **[江湖杂谈](chapters/06-zatan.org)** — 入门须知、拳中禁忌、他山之石与奇闻怪谈；也聊练拳为何不必苦大仇深。
7. **[实践篇](chapters/07-shijian.org)** — 回到无极式：一次站多久、什么时候站、脚下与眼睛有什么要求。

## 翻几句看看

> 周身虽动，而中轴不失；形体虽变，而中轴不断。

—— 第一章《形意拳》· [在身为轴](chapters/01-xingyi.org)

> 你用筷子去夹豆花吃，就是顺伸逆缩。你不往前伸，够不着豆花；你不把劲收回来，豆花又让你给夹断了。

—— 第二章《内劲今解》· [顺中用逆](chapters/02-neijing.org)

> 所谓“物来则应”，这物都还没来，你就先琢磨老半天怎么应了，这就是控制。

—— 第六章《江湖杂谈》· [练拳很苦](chapters/06-zatan.org)

## 看一页内文

<p align="center">
  <a href="docs/assets/inside-a5.png"><img src="docs/assets/inside-a5.png" alt="A5 版正文第 12 页：在身为轴与用心若镜，展示正文、标题和页眉排版" width="460"></a>
</p>

第一章《形意拳》正文第 12 页；点击图片可看大图。预览取自 A5 PDF，手机 PDF 与 EPUB 的排版另有适配。

## 源码与构建

这里也保存书稿、插图与出版工具，方便勘误和自行构建。

- [main.org](main.org) 串起 [chapters/](chapters/) 下的七章；[frontmatter.org](frontmatter.org) 与 [backmatter.org](backmatter.org) 包含序言、导读和附页。
- [book.org](book.org)、[phone.org](phone.org)、[epub.org](epub.org) 分别为 A5 PDF、手机 PDF 和 EPUB 入口；[head.org](head.org) 为公共排版设置。
- [content/img/](content/img/)、[covers/](covers/)、[scripts/](scripts/) 保存插图、封面设计与构建工具。

GNU/Linux x86_64 下，安装 Nix 与固定的 devenv 2.4.0 后运行：

```sh
devenv shell -- make check   # 构建两版 PDF、EPUB、全部封面并检查
```

安装步骤、分别构建各格式的方法、发布流程及检查局限见 **[BUILDING.org](BUILDING.org)**。[CI](.github/workflows/book-quality.yml) 在 push／PR 和手动触发时使用同一套锁定工具链，检查字体、引用、版面与 EPUB 规范，并保存质量报告。

封面仍为设计校样；正式印刷前须确认纸张、装订、出血与刀模。

## 贡献与许可

欢迎提交勘误、引文出处、素材来源与构建修复。请附上章节、文件和可复核依据；贡献要求与 AI 辅助披露见 [CONTRIBUTING.org](CONTRIBUTING.org)。

作者有权许可的书稿、说明与插图采用 **CC BY-NC-SA 4.0**；构建代码、排版模板和配置采用 **Apache-2.0**，按文件用途分别适用。引文、古书图版、平台图形和字体等第三方材料保留各自权利，不因收录而重新许可。

完整条款与例外见 [LICENSE](LICENSE)、[逐文件许可范围](LICENSE-SCOPE.csv) 和 [素材声明](ASSETS.org)。
