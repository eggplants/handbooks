# Summary

- [はじめに](README.md)

## 第 1 部 イントロダクション

- [イントロダクション](intro/README.md)
  - [ImageMagick とはなにか](intro/what-is-imagemagick.md)
  - [動作環境](intro/requirements.md)
  - [ImageMagick の導入](intro/install.md)
- [基本的な使い方](basics/README.md)
  - [`magick identify`: 画像の情報を見る](basics/identify.md)
  - [`magick`: 形式を変換する](basics/convert.md)
  - [`-resize`: 大きさを変える](basics/resize.md)
  - [`magick mogrify`: 複数の画像をまとめて処理する](basics/mogrify.md)

## 第 2 部 コマンドラインの考え方

- [コマンドラインの仕組み](cli/README.md)
  - [入力と出力のファイル名](cli/filenames.md)
  - [オプションの順番: 設定と操作](cli/order.md)
  - [画像リストと丸括弧](cli/image-list.md)
  - [`-format`: パーセントエスケープで情報を取り出す](cli/escapes.md)
  - [ジオメトリの書き方](cli/geometry.md)
  - [色の書き方](cli/colors.md)

## 第 3 部 加工する

- [大きさと形](geometry/README.md)
  - [`-filter` / `-thumbnail` / `-sample`: 縮小の質と速さを選ぶ](geometry/resize.md)
  - [`-crop` / `-trim` / `+repage`: 切り抜く](geometry/crop.md)
  - [`-rotate` / `-flip` / `-flop`: 回す、裏返す](geometry/rotate.md)
  - [`-extent` / `-border` / `-gravity`: キャンバスと余白](geometry/canvas.md)
- [色](color/README.md)
  - [`-colorspace` / `-profile`: 色空間とプロファイル](color/colorspace.md)
  - [`-depth` / `-colors` / `-dither`: ビット深度と減色](color/depth.md)
  - [`-alpha` / `-background` / `-flatten`: 透明を扱う](color/alpha.md)
- [画質の調整](adjust/README.md)
  - [`-level` / `-gamma` / `-brightness-contrast`: 明るさとコントラスト](adjust/levels.md)
  - [`-blur` / `-sharpen` / `-unsharp`: ぼかしとシャープ](adjust/blur-sharpen.md)
  - [`-channel` / `-evaluate` / `-fx`: チャンネルと式](adjust/channels.md)
- [描画と文字](draw/README.md)
  - [`-draw`: 図形を描く](draw/shapes.md)
  - [`-font` / `-pointsize`: フォントを選ぶ](draw/fonts.md)
  - [`-annotate` / `label:` / `caption:`: 文字を描く](draw/text.md)
  - [`gradient:` / `xc:` / `pattern:`: 画像を生成する](draw/generate.md)
- [合成](compose/README.md)
  - [`-composite` / `-compose`: 画像を重ねる](compose/composite.md)
  - [`-append` / `+append`: 画像を並べる](compose/append.md)
  - [`magick montage`: コンタクトシートを作る](compose/montage.md)
- [アニメーションと複数ページ](frames/README.md)
  - [`-delay` / `-loop` / `-layers`: アニメーション GIF を作る](frames/animated-gif.md)
  - [PDF と SVG を読む](frames/pdf-svg.md)
- [形式ごとの設定](formats/README.md)
  - [JPEG](formats/jpeg.md)
  - [PNG](formats/png.md)
  - [WebP と AVIF](formats/webp-avif.md)
- [メタデータと比較](meta/README.md)
  - [EXIF と向き](meta/exif.md)
  - [`magick compare`: 画像の差を測る](meta/compare.md)

## 第 4 部 設定と運用

- [設定ファイル](config/README.md)
  - [`policy.xml`: 何を許すかを決める](config/policy.md)
  - [環境変数](config/environment.md)
- [速度と資源](performance/README.md)
  - [`-limit`: メモリとディスクの上限を決める](performance/limits.md)
  - [大きな画像を速く処理する](performance/large-images.md)
- [プログラムから使う](api/README.md)
  - [Magick++: C++ から使う](api/magickpp.md)

## 第 5 部 レシピ

- [レシピ](recipes/README.md)
  - [ブログ用の写真を整える](recipes/blog-photos.md)
  - [サムネイルを一括で作る](recipes/thumbnails.md)
  - [スクリーンショットに影と余白を付ける](recipes/screenshot.md)
  - [文字入りの OGP 画像を作る](recipes/ogp.md)

## 付録

- [オプションの分類](appendix/options.md)
- [`-compose` の演算子](appendix/compose.md)
- [ImageMagick 6 からの移行](appendix/migration.md)
- [見本の画像](appendix/samples.md)
- [エラーメッセージの読み方](appendix/errors.md)
