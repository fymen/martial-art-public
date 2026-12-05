# 《不正经拳论》双勒口封面 v1

沿用当前 A5 正封面、封底和书脊的原生 TeX 设计，增加左右各 75 mm 的勒口。暖白底 `#F7F4ED`、墨色宋体 `#303731`、凤凰印泥红 `#8F3D32`。

## 审阅文件

- [完整展开预览](cover-flaps-preview.png)：从左到右为后勒口、封底、书脊、正封面、前勒口。
- [完整展开 PDF](cover-flaps.pdf)：458 × 210 mm，文字和凤标为矢量，公众号二维码沿用原有位图。
- [折线说明校样](layout-proof-preview.png) 与 [校样 PDF](layout-proof.pdf)。虚线只出现在校样中。
- [前勒口](front-flap-preview.png) 与 [后勒口](back-flap-preview.png)。
- [勒口文案](copy.json)：前勒口逐段摘自 `frontmatter.org`“序言”，后勒口逐段摘自 `backmatter.org`“忆旧”，未添加虚构履历。

后勒口底部使用书末现有公众号入口 `content/img/id_wechat.jpg`（“不正经拳论”公众号），原图完整嵌入，不重绘二维码。已检查版面呈现，实物打样后仍需用微信扫码确认。

## 重新生成

在仓库根目录执行 `make covers-flaps`。需要 XeLaTeX、思源宋体 SC、Poppler 和 ImageMagick。

`python3 covers/book-publication-flaps-v1/build.py --flap 75 --spine 12` 可调整勒口宽度和书脊宽度。展开总宽度为 `2 × 148 + 2 × 勒口宽度 + 书脊宽度`。脚本从当前正封面、封底与书脊 TeX 源重新编译；本目录的同名 TeX 为该版编译快照，勒口文案编辑 `copy.json`，版式编辑 `build.py`。

脚本核对摘文是否仍出现在当前书稿，检查页数、页面尺寸、导出文字、字体嵌入及缺字和溢出日志，结果写入 `manifest.json`。

书脊 12 mm 为设计示意；当前为无出血设计稿。最终书脊、勒口折线补偿及出血尺寸应按内页纸张、装订和印厂刀模确认后调整。
