# アニメーションと複数ページ

ImageMagick は 1 つのファイルの中に複数の画像を持つ形式を、画像リストとして扱う。アニメーション GIF のフレームも、PDF のページも、リストの中の 1 枚の画像である。

- フレームを並べて、アニメーション GIF を作る。作ったあとの加工にも決まりごとがある（[「`-delay` / `-loop` / `-layers`: アニメーション GIF を作る」](animated-gif.md)）。
- PDF や SVG のような、ベクターの形式を、画像として読み込む（[「PDF と SVG を読む」](pdf-svg.md)）。

PDF を読むには Ghostscript が、SVG を読むには、ビルドに組み込まれた SVG の描画機能が要る（[「動作環境」](../intro/requirements.md)）。
