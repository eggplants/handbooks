# ディレクトリの動画をまとめて変換する

カメラから取り込んだ `.mov` がディレクトリに数十本ある。すべてを同じ設定で MP4 に変換したい。`ffmpeg` は一回の実行で一つの変換をするコマンドなので、複数のファイルを処理するには、シェルのループから繰り返し呼ぶ。

例として、`src` に三本の動画を用意する。ファイル名には空白を含めてある。

```console
$ mkdir src out
$ for n in 1 2 3; do ffmpeg -v error -f lavfi -i testsrc2=size=640x360:rate=30 -f lavfi -i sine=frequency=${n}00 -t 2 "src/clip $n.mov"; done
$ ls src
clip 1.mov
clip 2.mov
clip 3.mov
```

## `for` で回す

```console
$ for f in src/*.mov; do ffmpeg -v error -nostdin -i "$f" -c:v libx264 -crf 23 -c:a aac "out/$(basename "${f%.*}").mp4"; done
$ ls out
clip 1.mp4
clip 2.mp4
clip 3.mp4
```

ループの中身を分けて読む。

| 部分 | 意味 |
|---|---|
| `for f in src/*.mov` | `src` の `.mov` を一つずつ `f` に入れる |
| `"$f"` | ファイル名。空白を含んでもよいよう、引用符で囲む |
| `${f%.*}` | `f` から最後の拡張子を取り除いたもの |
| `basename` | ディレクトリの部分を取り除く |
| `-nostdin` | `ffmpeg` に標準入力を読ませない |

`src/clip 1.mov` は、`${f%.*}` で `src/clip 1` に、`basename` で `clip 1` になり、出力は `out/clip 1.mp4` になる。

## `-nostdin` を付ける理由

`for` のループでは、`-nostdin` がなくても動く。必要になるのは、ファイルの一覧を標準入力から読むループである。一覧をファイルに書いておき、`while read` で一行ずつ読む形にすると、問題が起きる。

```console
$ rm out/*
$ ls src/*.mov > list.txt
$ while read -r f; do echo "変換: $f"; ffmpeg -v error -i "$f" -c:v libx264 -preset slow -vf scale=1280:-2 "out/$(basename "${f%.*}").mp4"; done < list.txt
変換: src/clip 1.mov
変換: rc/clip 2.mov
[in#0 @ 0x5b2b117669c0] Error opening input: No such file or directory
Error opening input file rc/clip 2.mov.
Error opening input files: No such file or directory
変換: src/clip 3.mov
$ ls out
clip 1.mp4
clip 3.mp4
```

**二本めのファイル名が先頭の一文字を失っている。** `ffmpeg` は、実行中にキー操作を受け付けるために標準入力を読む。ループの標準入力は `list.txt` につながっているので、`ffmpeg` が次の行の `s` を一文字読み取ってしまい、`read` には `rc/clip 2.mov` が渡った。

`-nostdin` を付けると、`ffmpeg` は標準入力に触らない。

```console
$ rm -f out/*
$ while read -r f; do echo "変換: $f"; ffmpeg -v error -nostdin -i "$f" -c:v libx264 -preset slow -vf scale=1280:-2 "out/$(basename "${f%.*}").mp4"; done < list.txt
変換: src/clip 1.mov
変換: src/clip 2.mov
変換: src/clip 3.mov
$ ls out
clip 1.mp4
clip 2.mp4
clip 3.mp4
```

スクリプトから `ffmpeg` を呼ぶときは、ループの形に関係なく、いつも `-nostdin` を付けておくとよい。

## 変換済みのものを飛ばす

途中で止めたあとにやり直すと、変換済みのファイルに対しても、上書きするかどうかを尋ねられる。`-nostdin` を付けていると答えられないので、そのファイルは失敗として扱われる。出力がすでにあれば飛ばすようにしておく。

```console
$ rm "out/clip 2.mp4"
$ for f in src/*.mov; do o="out/$(basename "${f%.*}").mp4"; if [ -e "$o" ]; then echo "済み: $o"; continue; fi; echo "変換: $f"; ffmpeg -v error -nostdin -i "$f" -c:v libx264 -crf 23 -c:a aac "$o"; done
済み: out/clip 1.mp4
変換: src/clip 2.mov
済み: out/clip 3.mp4
```

`ffmpeg` の `-n` でも、出力があれば上書きせずに終わる。ただし、`-n` は終了コードが 0 以外になるので、失敗と区別がつかない。シェルの側で確かめるほうが扱いやすい。

**途中で止めた変換は壊れた出力を残す。** 出力のファイルがあるからといって、変換が終わっているとは限らない。確実にするには、一時的な名前で書き出して、成功したときだけ本来の名前に変える。

```console
$ rm out/*
$ for f in src/*.mov; do o="out/$(basename "${f%.*}").mp4"; [ -e "$o" ] && continue; ffmpeg -v error -nostdin -y -i "$f" -c:v libx264 -crf 23 -c:a aac "$o.part.mp4" && mv "$o.part.mp4" "$o"; done
$ ls out
clip 1.mp4
clip 2.mp4
clip 3.mp4
```

`&&` は、`ffmpeg` が成功したときだけ `mv` を実行する。一時的な名前の末尾を `.mp4` にしているのは、`ffmpeg` が拡張子から出力の形式を決めるためである。

## 条件に合うものだけを変換する

H.264 ではない動画だけを変換したい、4K のものだけを縮めたい、というときは、`ffprobe` で調べてから分岐する。例として、H.265 の動画を一本足す。

```console
$ ffmpeg -v error -i input.mp4 -c:v libx265 -t 1 "src/clip 4.mov"
$ for f in src/*.mov; do c=$(ffprobe -v error -select_streams v:0 -show_entries stream=codec_name -of default=nw=1:nk=1 "$f"); echo "$c: $f"; done
h264: src/clip 1.mov
h264: src/clip 2.mov
h264: src/clip 3.mov
hevc: src/clip 4.mov
```

コーデックが `h264` でないものだけを変換し、`h264` のものはコピーで済ませる。

```console
$ rm out/*
$ for f in src/*.mov; do o="out/$(basename "${f%.*}").mp4"; c=$(ffprobe -v error -select_streams v:0 -show_entries stream=codec_name -of default=nw=1:nk=1 "$f"); if [ "$c" = h264 ]; then ffmpeg -v error -nostdin -i "$f" -c copy "$o"; else ffmpeg -v error -nostdin -i "$f" -c:v libx264 -crf 23 -c:a copy "$o"; fi; done
$ for f in out/*.mp4; do echo "$(ffprobe -v error -select_streams v:0 -show_entries stream=codec_name -of default=nw=1:nk=1 "$f"): $f"; done
h264: out/clip 1.mp4
h264: out/clip 2.mp4
h264: out/clip 3.mp4
h264: out/clip 4.mp4
```

## 下の階層まで探す

サブディレクトリの中まで探すときは、`find` を使う。ファイル名に空白や改行があっても壊れないよう、`-print0` と `read -d ''` を組み合わせる。

```console
$ find src -name '*.mov' -print0 | while IFS= read -r -d '' f; do echo "$f"; done
src/clip 4.mov
src/clip 3.mov
src/clip 2.mov
src/clip 1.mov
```

このループも標準入力から読むので、中で `ffmpeg` を呼ぶときは `-nostdin` が欠かせない。

## 並列に実行する

libx264 は一つの変換で複数の CPU コアを使うので、同時に何本も走らせても、あまり速くならない。小さな動画が大量にあるときや、ストリームコピーのようにコアを使い切らない処理では、並列にすると速くなる。`xargs` の `-P` で、同時に走らせる数を指定する。

```console
$ rm out/*
$ find src -name '*.mov' -print0 | xargs -0 -P 4 -I{} sh -c 'ffmpeg -v error -nostdin -i "$1" -c:v libx264 -crf 23 -c:a aac "out/$(basename "${1%.*}").mp4"' _ {}
$ ls out
clip 1.mp4
clip 2.mp4
clip 3.mp4
clip 4.mp4
```

`xargs` がファイル名を一つずつ `sh -c` に渡し、その中で `ffmpeg` を呼んでいる。ファイル名は `$1` として受け取る。`-P 4` で、同時に四つまで走る。
