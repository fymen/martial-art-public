# 《不正经拳论》正式出版封面样张 v1

- `cover-a5.tex`：可编辑矢量排版源。
- `build.py`：将源稿编译、检查并输出到 `covers/book-publication-v1/`。
- 构建产物包括矢量 PDF、高分辨率 PNG/JPG 和预览图，均保存在上述输出目录。

暖白底 `#F7F4ED`、墨色文字 `#303731`、凤凰印泥红 `#8F3D32`。主标题使用粗宋体，保持一行；副标题、作者与底部署名形成清晰层级。凤凰依据图形实际重心做了轻微光学校正。

文案：不正经拳论／内家拳研习心得／风茂 著／不正经拳社 出品。

这是 A5 正封面设计样张；书脊与封底源稿位于同级的 `../book-publication-wrap-v1/`。电脑端书稿直接嵌入该矢量 PDF，手机和 EPUB 继续使用各自原有封面。

在仓库根目录运行 `make covers` 可重新生成所有封面相关产物；只生成正封面时运行 `make covers/book-publication-v1/cover-a5.pdf`。需要 XeLaTeX、思源宋体 SC、Poppler 和 ImageMagick。
