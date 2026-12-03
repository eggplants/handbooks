# `-ss` / `-t` / `-to`: 範囲を切り出す

動画の 4 秒めから 3 秒間だけが欲しい。開始位置を `-ss` で、長さを `-t` で指定する。

```console
$ ffmpeg -v error -ss 4 -i input.mp4 -t 3 cut.mp4
$ ffprobe -v error -show_entries format=duration -of csv=p=0 cut.mp4
3.000000
```

`-ss 4` は入力のオプションとして `-i` の前に書いた。`ffmpeg` は入力の 4 秒めまで読み飛ばしてから、デコードを始める。`-t 3` は出力のオプションで、出力が 3 秒になったら書くのをやめる。

## 時刻の書き方

時刻と長さは、秒の数値か、`時:分:秒` の形で書く。

| 書き方 | 意味 |
|---|---|
| `90` | 90 秒 |
| `1:30` | 1 分 30 秒 |
| `01:02:03.5` | 1 時間 2 分 3.5 秒 |
| `1500ms` | 1500 ミリ秒 |

```console
$ ffmpeg -v error -ss 0:04 -i input.mp4 -t 1500ms short.mp4
$ ffprobe -v error -show_entries format=duration -of csv=p=0 short.mp4
1.500000
```

## `-t` と `-to` の違い

`-t` は長さを、`-to` は終わりの時刻を指定する。両方を書くと `-t` が優先される。

`-to` は、`-ss` と組み合わせるときに注意がいる。入力の `-ss` で読み飛ばすと、出力の時刻は 0 から数え直される。出力のオプションとして書いた `-to` はこの数え直した時刻で判定される。

```console
$ ffmpeg -v error -ss 4 -i input.mp4 -to 7 wrong.mp4
$ ffprobe -v error -show_entries format=duration -of csv=p=0 wrong.mp4
6.000000
```

**4 秒めから 7 秒めまでの 3 秒間を切り出したつもりが、6 秒の動画になった。** `-to 7` は「出力が 7 秒になるまで」と解釈され、入力が 10 秒で終わったので、4 秒めから最後までの 6 秒が書き出された。

元の動画の時刻で終わりを指定したいときは、`-to` も入力のオプションとして `-i` の前に書く。

```console
$ ffmpeg -v error -ss 4 -to 7 -i input.mp4 right.mp4
$ ffprobe -v error -show_entries format=duration -of csv=p=0 right.mp4
3.000000
```

迷うなら、長さで指定する `-t` を使えば、この食い違いは起きない。

## `-ss` を書く位置

`-ss` は出力のオプションとしても書ける。

```console
$ ffmpeg -v error -i input.mp4 -ss 4 -t 3 cut2.mp4
$ ffprobe -v error -show_entries format=duration -of csv=p=0 cut2.mp4
3.000000
```

結果は同じ 3 秒の動画だが、途中の処理が違う。入力のオプションとして書いた `-ss` はファイルの中をその位置まで飛ぶ。出力のオプションとして書いた `-ss` は入力を先頭からデコードして、その位置に達するまでのフレームを捨てる。10 秒の動画では差が分からないが、2 時間の動画の終わり近くを切り出すなら、先頭から 2 時間ぶんをデコードして捨てることになる。

再エンコードするなら、どちらに書いても指定した位置から正確に始まる。そのため、特に理由がなければ入力のオプションとして `-i` の前に書く。出力の側に書く必要があるのは、フィルターが入力の先頭からの時刻を使う場合である。字幕を焼き込む `subtitles` フィルターがその例で、[「`drawtext` / `subtitles`: 文字と字幕を焼き込む」](../filters/text.md)で扱う。

## `-sseof`: 終わりから数える

最後の 2 秒だけが欲しいときは、`-sseof` に負の値を渡す。ファイルの終わりを 0 として、そこからさかのぼった位置から読み始める。

```console
$ ffmpeg -v error -sseof -2 -i input.mp4 tail.mp4
$ ffprobe -v error -show_entries format=duration -of csv=p=0 tail.mp4
2.000000
```

## 再エンコードせずに切る

ここまでの例はどれも映像と音声をエンコードし直している。`-c copy` を足せば、圧縮し直さずに切り出せる。

```console
$ ffmpeg -v error -ss 4 -i input.mp4 -t 3 -c copy fast.mkv
$ ffprobe -v error -show_entries format=duration -of csv=p=0 fast.mkv
7.066000
```

**3 秒を指定したのに、7 秒の動画ができた。** ストリームコピーでは映像を好きな位置から始めることができない。理由と対処を[「キーフレームと `-c copy`: 切り口がずれる理由」](keyframes.md)で説明する。
