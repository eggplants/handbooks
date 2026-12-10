# エラーメッセージの読み方

ImageMagick は、失敗や気になる点があると、標準エラー出力にメッセージを出す。メッセージは英語で、長く見えるが、決まった形に沿っている。形が分かれば、どこを読めばよいかが分かる。

## メッセージの形

```console
$ magick missing.png out.png
magick: unable to open image 'missing.png': No such file or directory @ error/blob.c/OpenBlob/3727.
```

メッセージは 4 つの部分でできている。

| 部分 | 例 | 意味 |
|---|---|---|
| プログラム名 | `magick:` | メッセージを出したコマンド。`identify` や `mogrify` なら、その名前になる |
| 内容と対象 | ``unable to open image 'missing.png': No such file or directory`` | 何が起きたかと、その対象。対象は、引用符で囲まれることが多い |
| 種別 | `@ error/` | `error` は失敗、`warning` は警告、`fatal` は致命的な失敗 |
| 場所 | `blob.c/OpenBlob/3727` | ソースのファイル名、関数名、行番号。バージョンで変わるので、探すときは、ファイル名と関数名を手がかりにする |

警告（`warning`）は処理を止めない。画像は書かれて、終了コードは 0 になる。失敗（`error`）は終了コード 1 で終わる。存在しないオプションを渡すと、致命的な失敗（`fatal`）になり、終了コードは 11 だった。

## 読めない

入力のファイルが読めないときは、原因によって、メッセージが変わる。

```console
$ echo 'not an image' > fake.png
$ magick fake.png out.png
magick: improper image header `fake.png' @ error/png.c/ReadPNGImage/3961.
$ echo x > data.unknown
$ magick data.unknown out.png
magick: no decode delegate for this image format `data.unknown' @ error/constitute.c/ReadImageInternal/739.
```

ファイルがないときは、最初の例のとおり `unable to open image` になる。拡張子は合っていても中身が違うときは `improper image header`、形式を決められないときは `no decode delegate for this image format` になる。`no decode delegate` は、形式を読む部品（デコーダーか、外部のプログラム）が見つからないときのメッセージで、`policy.xml` が形式を禁止したときにも続けて出る（[「`policy.xml`: 何を許すかを決める」](../config/policy.md)）。読める形式は `magick -list format` で確かめる。

## 引数が違う

```console
$ magick scene.png -resize abc out.png
magick: invalid argument for option '-resize' 'abc' at CLI arg 2 @ error/operation.c/CLISimpleOperatorImage/3277.
$ magick scene.png -foo out.png
magick: unrecognized option `-foo' at CLI arg 2 @ fatal/magick-cli.c/ProcessCommandOptions/658.
$ magick scene.png -filter Bessel -resize 50% out.png
magick: unrecognized image filter '-filter' 'Bessel' at CLI arg 2 @ error/operation.c/CLISettingOptionInfo/895.
$ magick scene.png -fx 'u+' out.png
magick: Expected operand after operator at '' @ error/fx.c/TranslateExpression/2868.
```

オプションの引数が書式に合わないと `invalid argument for option`、存在しないオプションは `unrecognized option` になる。名前を選ぶ引数が一覧にないときは、`unrecognized image filter` のように、一覧の種類が出る。`magick -list filter` のように、`-list` で、選べる名前を確かめる。`-fx` の式が不完全なときは、`Expected operand after operator` と、式の問題を指摘する。

色の名前を間違えたときのメッセージは、オプションによって違う。`-background` は、色だけを受け取るので、`unrecognized color` の警告になる。同じ警告が 1 回の実行で何度も出ることがある。`-fill` は、色のほかに、模様にする画像のファイル名も受け取る。色の名前を間違えると、画像のファイル名として読もうとして、`no decode delegate` になる。

```console
$ magick scene.png -background nocolor -rotate 10 out.png
magick: unrecognized color `nocolor' @ warning/color.c/GetColorCompliance/1066.
magick: unrecognized color `nocolor' @ warning/color.c/GetColorCompliance/1066.
magick: unrecognized color `nocolor' @ warning/color.c/GetColorCompliance/1066.
$ magick scene.png -fill nocolor -draw 'point 1,1' out.png
magick: no decode delegate for this image format `nocolor' @ error/constitute.c/ReadImageInternal/739.
```

## 警告で終わる

警告は、結果の画像が書かれたあとに出ることがある。終了コードは 0 なので、スクリプトからは成功に見える。

```console
$ magick scene.png -font NoSuchFont -annotate +10+30 Hi out.png
magick: unable to read font `NoSuchFont' @ warning/annotate.c/RenderType/1027.
$ magick scene.png -crop 10x10+500+500 +repage out.png
magick: geometry does not contain image ("10x10+500+500") `scene.png' @ warning/transform.c/CropImage/637.
$ magick identify out.png
out.png PNG 1x1 1x1+0+0 8-bit Grayscale Gray 308B 0.000u 0:00.000
$ head -c 4000 photo.jpg > cut.jpg
$ magick cut.jpg out.png
magick: Premature end of JPEG file `cut.jpg' @ warning/jpeg.c/JPEGWarningHandler/670.
magick: Corrupt JPEG data: premature end of data segment `cut.jpg' @ warning/jpeg.c/JPEGWarningHandler/670.
$ magick -quiet cut.jpg -format '%wx%h 上端 %[pixel:p{10,10}] 下端 %[pixel:p{10,190}]\n' info:
320x200 上端 srgb(88,162,223) 下端 srgb(128,128,128)
```

`unable to read font` は、フォントが見つからない警告で、文字は、既定のフォントで描かれる。`-crop` が画像の外を指すと、`geometry does not contain image` の警告が出て、出力は 1×1 の画像になる。途中で切れた JPEG は `Premature end of JPEG file` の警告を出したあと、大きさはそのままで、読めた上の部分だけが画像になり、残りは灰色（128,128,128）で埋まる。`-quiet` を付けると、警告は表示されない。

**警告があっても、終了コードは 0 のままである。** 警告があると終了コードを 1 にする `-regard-warnings` も、試した範囲では、色の名前の警告にだけ効いた。フォントの警告、`-crop` の警告、途中で切れた JPEG の警告では、終了コードが 0 のままだった。スクリプトで警告を確実に拾うには、標準エラー出力を取り出して、中身があるかを調べる。

```console
$ magick -regard-warnings scene.png -background nocolor -rotate 10 out.png
magick: unrecognized color `nocolor' @ warning/color.c/GetColorCompliance/1066.
magick: unrecognized color `nocolor' @ warning/color.c/GetColorCompliance/1066.
magick: unrecognized color `nocolor' @ warning/color.c/GetColorCompliance/1066.
$ magick -regard-warnings cut.jpg out.png
magick: Premature end of JPEG file `cut.jpg' @ warning/jpeg.c/JPEGWarningHandler/670.
magick: Corrupt JPEG data: premature end of data segment `cut.jpg' @ warning/jpeg.c/JPEGWarningHandler/670.
$ magick cut.jpg out.png 2> warnings.txt
$ test -s warnings.txt && echo '警告が出た'
警告が出た
```

## 書き込めない

```console
$ magick scene.png /nonexistent-dir/out.png
magick: unable to open image '/nonexistent-dir/out.png': No such file or directory @ error/blob.c/OpenBlob/3727.
magick: WriteBlob Failed `/nonexistent-dir/out.png' @ error/png.c/MagickPNGError/1308.
$ magick scene.png out.nosuchext
$ magick identify out.nosuchext
out.nosuchext PNG 320x200 320x200+0+0 8-bit sRGB 6606B 0.000u 0:00.000
$ magick scene.png nosuchfmt:out.png
$ ls 'nosuchfmt:out.png'
nosuchfmt:out.png
```

出力先のディレクトリがないと、`unable to open image` に続いて、`WriteBlob Failed` が出る。拡張子から形式が決まらないときは、エラーにならず、入力の形式（ここでは PNG）で書かれる。`形式:` の接頭辞が未知の名前だと、その全体が、ファイル名として扱われる。

## 外部のプログラムが失敗する

PDF や PostScript は Ghostscript に読ませる。Ghostscript が失敗すると、Ghostscript 自身のメッセージが先に出て、そのあとに、ImageMagick の `FailedToExecuteCommand` が続く。

```console
$ printf 'not a pdf\n' > bad.pdf
$ magick bad.pdf out.png 2>&1 | grep -E '^(Error|GPL|magick)' | cut -c1-110
Error: /stackunderflow in --not--
GPL Ghostscript 10.02.1: Unrecoverable error, exit code 1
magick: FailedToExecuteCommand `'gs' -sstdout=%stderr -dQUIET -dSAFER -dBATCH -dNOPAUSE -dNOPROMPT -dMaxBitmap
```

## 一覧

ほかの章で扱ったメッセージも、まとめる。メッセージの末尾の `@ …` は省いた。

| メッセージ | 意味 | 詳しい説明 |
|---|---|---|
| ``no images found for operation `-resize'`` | 画像を読む前に、操作のオプションを書いた | [「オプションの順番: 設定と操作」](../cli/order.md) |
| `attempt to perform an operation not authorized by the security policy` | `policy.xml` で禁止された形式、ファイル名、機能を使った | [「`policy.xml`: 何を許すかを決める」](../config/policy.md) |
| `width or height exceeds limit` | 画像の幅か高さが、上限を超えた | [「`policy.xml`: 何を許すかを決める」](../config/policy.md) |
| `cache resources exhausted` | ピクセルキャッシュの置き場所（メモリ、ディスク）が足りない | [「`-limit`: メモリとディスクの上限を決める」](../performance/limits.md) |
| `time limit exceeded` | 処理が、時間の上限を超えた | [「`-limit`: メモリとディスクの上限を決める」](../performance/limits.md) |
| `FailedToExecuteCommand 'gs'` | Ghostscript が失敗した。PDF が壊れている、`gs` がない、実行できない | [「PDF と SVG を読む」](../frames/pdf-svg.md) |
| `no decode delegate for this image format` | 形式を決められない、形式を読む部品がない、または、`policy.xml` が形式を禁止した | [「入力と出力のファイル名」](../cli/filenames.md) |
