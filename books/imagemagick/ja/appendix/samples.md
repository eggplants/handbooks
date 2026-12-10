# 見本の画像

この本の例はどれも、同じ 5 つのファイルが置かれたディレクトリから始まる。例の `scene.png` や `phone.jpg` はそのディレクトリにあるファイルである。手元で試すときは、この付録のコマンドで、同じファイルを作れる。

| ファイル | 内容 |
|---|---|
| `scene.png` | 風景の絵。320×200 で、透明度がなく、700 色でできている |
| `photo.jpg` | `scene.png` を、品質 92 の JPEG にしたもの |
| `phone.jpg` | `scene.png` の一部（150×200）を、横向きに（200×150）保存して、EXIF の向きを 6 にしたもの。機種と、撮影の条件と、位置情報（北緯 35 度、東経 135 度）が入っている |
| `logo.png` | 透明な背景の上に、青い角丸のバッジと、白い文字 A を描いたもの。128×128 |
| `icon.svg` | 手で書いたベクター画像。128×128 の青い角丸の四角に、黄色い円が 1 つある |

`phone.jpg` の機種と位置情報は、例のために付けた架空の値である。

## 同じファイルを作る

作業用のディレクトリを作って、順に実行する。`scene.png` は、グラデーションの背景に、図形を重ねて描く。ここで使うフォント（`DejaVu-Sans-Bold`）と、`exiftool` は、手元にもあるものとする。

```console
$ mkdir fx
$ cd fx
$ magick -size 320x200 gradient:'#4f9fe0-#fbeed2' \
  -fill white -draw 'ellipse 70,36 26,9 0,360' -draw 'ellipse 92,30 20,8 0,360' -draw 'ellipse 52,32 16,7 0,360' \
  -fill '#ffd23f' -draw 'circle 244,56 244,34' \
  -fill '#8fc9a0' -draw 'polygon 0,132 60,98 120,124 190,90 260,120 320,102 320,200 0,200' \
  -fill '#4f9a55' -draw 'polygon 0,164 80,136 150,154 230,130 320,152 320,200 0,200' \
  -fill '#f4efe6' -draw 'rectangle 58,132 112,170' \
  -fill '#c0392b' -draw 'polygon 52,132 85,106 118,132' \
  -fill '#7b4a2d' -draw 'rectangle 80,148 92,170' \
  -fill '#7ec8f0' -draw 'rectangle 64,140 74,150' -draw 'rectangle 98,140 106,150' \
  -fill '#6b4423' -draw 'rectangle 212,142 218,170' \
  -fill '#2f7d32' -draw 'circle 215,130 215,112' \
  -stroke '#5b3a1e' -strokewidth 1 \
  -draw 'line 126,152 126,172' -draw 'line 134,152 134,172' -draw 'line 142,152 142,172' \
  -draw 'line 150,152 150,172' -draw 'line 158,152 158,172' -draw 'line 166,152 166,172' \
  -draw 'line 124,158 168,158' -draw 'line 124,166 168,166' \
  -alpha off -depth 8 -strip scene.png
```

`photo.jpg` と `phone.jpg` は `scene.png` から作る。`phone.jpg` は、`-rotate -90` で絵を横に倒してから、`exiftool` で、向きと撮影の情報を書き込む。

```console
$ magick scene.png -quality 92 -strip photo.jpg
$ magick scene.png -crop 150x200+30+0 +repage -rotate -90 -quality 92 -strip phone.jpg
$ exiftool -q -overwrite_original -Orientation#=6 -Make=Acme -Model='Acme Phone 3' \
  -DateTimeOriginal='2026:11:03 14:21:05' -ExposureTime=1/250 -FNumber=1.8 -ISO=64 \
  -GPSLatitudeRef=N -GPSLatitude=35.0 -GPSLongitudeRef=E -GPSLongitude=135.0 phone.jpg
$ magick -size 128x128 xc:none -fill '#3f7bdc' -draw 'roundrectangle 8,8 119,119 24,24' \
  -font DejaVu-Sans-Bold -pointsize 84 -fill white -gravity center -annotate +0+4 'A' -depth 8 -strip logo.png
$ cat > icon.svg <<'EOF'
<svg xmlns="http://www.w3.org/2000/svg" width="128" height="128" viewBox="0 0 128 128">
  <rect x="8" y="8" width="112" height="112" rx="24" fill="#3f7bdc"/>
  <circle cx="64" cy="64" r="30" fill="#ffd23f"/>
</svg>
EOF
```

作ったファイルがこの本の例で使うファイルと同じかどうかを、バイト単位で確かめる。

```console
$ for f in scene.png photo.jpg phone.jpg logo.png icon.svg; do cmp $f ../$f && echo "$f: 同じ"; done
scene.png: 同じ
photo.jpg: 同じ
phone.jpg: 同じ
logo.png: 同じ
icon.svg: 同じ
$ cd ..
```

## ICC プロファイルとポリシーのひな形

次のファイルは ImageMagick のソースの `config/` ディレクトリにある。この本の例では作業ディレクトリにコピーして使う。

| ファイル | 内容 |
|---|---|
| `sRGB.icm` | sRGB の ICC プロファイル |
| `cmyk.icm` | CMYK の ICC プロファイル |
| `policy-open.xml`、`policy-limited.xml`、`policy-secure.xml`、`policy-websafe.xml` | `policy.xml` のひな形 |

プロファイルは、色の章（[「`-colorspace` / `-profile`: 色空間とプロファイル」](../color/colorspace.md)）、ひな形は、設定の章（[「`policy.xml`: 何を許すかを決める」](../config/policy.md)）で使った。

## 組み込みの画像と、生成する画像

ファイルがなくても使える画像が、ImageMagick には組み込まれている。名前の最後に `:` を付けて、入力のファイル名として書く。

```console
$ magick montage rose: logo: wizard: granite: netscape: -tile 5x1 -geometry 120x120+6+6 -background '#fffaf0' -depth 8 builtin.png
$ for s in rose: logo: wizard: granite: netscape:; do magick $s -format "$s %wx%h\n" info:; done
rose: 70x46
logo: 640x480
wizard: 480x640
granite: 128x128
netscape: 216x144
```

![組み込みの 5 枚の画像が 1 行に並ぶ。左から、赤いバラの写真、魔法使いと文字の入った ImageMagick のロゴ、製図台に向かう魔法使い、灰色の石のような模様、色見本の格子](../images/builtin.png)

上の画像は左から `rose:`、`logo:`、`wizard:`、`granite:`、`netscape:` である。大きさは、`rose:` が 70×46、`logo:` が 640×480、`wizard:` が 480×640、`granite:` が 128×128、`netscape:` が 216×144 である。

大きさや色を指定して作る画像は、[「`gradient:` / `xc:` / `pattern:`: 画像を生成する」](../draw/generate.md)と、[「`-annotate` / `label:` / `caption:`: 文字を描く」](../draw/text.md)で扱った。
