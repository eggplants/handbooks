# PNG

PNG は、画質が劣化しない形式である。`-quality` で決まるのは、画質ではなく、圧縮の手間だけである。

## `-quality`: 圧縮の手間を決める

PNG の `-quality` は、十の位が zlib の圧縮の強さ（0 から 9）、一の位が行ごとのフィルターの種類を表す。何も指定しなければ 75 で、圧縮の強さ 7 と、適応フィルターになる。

```console
$ for q in 10 75 95; do magick scene.png -quality $q pq$q.png; printf 'quality %s: %s バイト\n' $q $(wc -c < pq$q.png); done
quality 10: 7715 バイト
quality 75: 6606 バイト
quality 95: 6296 バイト
$ magick compare -metric AE pq10.png pq95.png null:
0 (0)
```

`-quality 95` は、強さ 9 と適応フィルターで、いちばん小さくなった。`compare` が 0 を出したので、画素は一致している。画質は変わらない。

圧縮の強さと、フィルターを別々に決めたいときは、`-define` を使う。`-define` の値のほうが `-quality` より優先される。

```console
$ magick scene.png -define png:compression-level=9 -define png:compression-filter=5 level9.png
$ magick scene.png -define png:compression-level=1 level1.png
$ ls -l level9.png level1.png | awk '{print $5, $9}'
7715 level1.png
6296 level9.png
```

強さ 9 は強さ 1 より小さい代わりに、書き出しに時間が掛かる。

## パレット形式と、トゥルーカラー

PNG は色の持ち方を三つから選べる。出力のファイル名に付ける接頭辞で決める。

| 指定 | 内容 |
|---|---|
| `png8:` | パレット形式（256 色まで）。透明は、透明か不透明かの 2 段階になる |
| `png24:` | 赤、緑、青の各 8 ビット。透明は、透明か不透明かの 2 段階になる |
| `png32:` | 赤、緑、青、アルファの各 8 ビット。半透明をそのまま持てる |

`logo.png` は、縁がなめらかになるように、半透明の画素を持っている。書き出した画像のアルファの値が、何種類あるかを数える。

```console
$ for t in png8 png24 png32; do magick logo.png $t:logo-$t.png; done
$ magick logo.png logo-auto.png
$ for f in logo.png logo-png8.png logo-png24.png logo-png32.png logo-auto.png; do printf '%s: ' $f; magick $f -alpha extract -format '%k 種類\n' info:; done
logo.png: 17 種類
logo-png8.png: 2 種類
logo-png24.png: 2 種類
logo-png32.png: 17 種類
logo-auto.png: 17 種類
```

元の `logo.png` は 17 種類だった。`png8:` と `png24:` は 2 種類になり、半透明の縁が失われる。`png32:` は 17 種類のまま残る。接頭辞を付けない `logo-auto.png` も 17 種類のままだった。

色の持ち方は PNG の仕様で決まった番号（`color_type`）で表され、`identify` の `%[png:IHDR.color_type]` で読める。接頭辞なしで書いた画像の色の持ち方を、`png32:` で書いた画像を保存し直した場合と合わせて確かめる。

```console
$ magick logo-png32.png logo-resave.png
$ magick identify -format '%f: %[png:IHDR.color_type]、%b\n' logo-png8.png logo-png24.png logo-png32.png logo-auto.png logo-resave.png scene.png
logo-png8.png: 3 (Indexed)、1306B
logo-png24.png: 2 (Truecolor)、1968B
logo-png32.png: 6 (RGBA)、2564B
logo-auto.png: 3 (Indexed)、1815B
logo-resave.png: 3 (Indexed)、1815B
scene.png: 2 (Truecolor)、6394B
```

接頭辞を付けないと、`magick` は、色数が 256 以下で、8 ビットに収まる画像を、パレット形式で書く。半透明の値もパレットの色の一部として持てる。そのため、`logo-auto.png` は、半透明の縁を残したまま、`png32:` より小さくなった（1815 バイトと 2564 バイト）。`png32:` で書いた RGBA の PNG を、接頭辞なしで保存し直した `logo-resave.png` もパレット形式になった。700 色ある `scene.png` は、色数が多いので、トゥルーカラーで書かれる。

### 16 ビットのまま書かれる画像

`gradient:` や `-draw` で作った画像は 16 ビットで内部に持たれる。色数が少なくても、そのまま書くと、16 ビットのトゥルーカラーの PNG になる。`-depth 8` を付けると、パレット形式で書かれ、ファイルが小さくなる。

```console
$ magick -size 64x64 gradient:red-blue -colors 16 g16.png
$ magick -size 64x64 gradient:red-blue -colors 16 -depth 8 g8.png
$ magick identify -format '%f: %z ビット、%[png:IHDR.color_type]、%b\n' g16.png g8.png
g16.png: 16 ビット、2 (Truecolor)、853B
g8.png: 4 ビット、3 (Indexed)、502B
```

`-define png:color-type=3` でも、パレット形式にできる。`png:color-type` には、PNG の仕様の色の種類の番号を渡す（0 がグレースケール、2 がトゥルーカラー、3 がパレット、4 がグレースケールとアルファ、6 がトゥルーカラーとアルファ）。

## 余計な情報を消す

EXIF などのメタデータは PNG にも書き込まれる。ウェブに出す画像は `-strip` で消すと、ファイルが小さくなる。

```console
$ magick phone.jpg phone.png
$ magick phone.jpg -strip phone-strip.png
$ ls -l phone.png phone-strip.png | awk '{print $5, $9}'
12680 phone-strip.png
13981 phone.png
```
