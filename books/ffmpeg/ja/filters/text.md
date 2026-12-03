# `drawtext` / `subtitles`: 文字と字幕を焼き込む

動画に題名を入れたい。確認用の動画に、時刻を表示しておきたい。字幕を、プレーヤーの設定に関係なく必ず表示させたい。映像の中に文字を描き込む処理を、焼き込みと呼ぶ。焼き込んだ文字は絵の一部になるので、あとから消すことも、表示を切り替えることもできない。

文字を一つ置くなら `drawtext`、字幕ファイルを時刻どおりに表示するなら `subtitles` を使う。

## `drawtext`: 文字を描く

```console
$ ffmpeg -v error -i input.mp4 -vf "drawtext=text=Sample:fontsize=64:fontcolor=white:x=40:y=40:box=1:boxcolor=black@0.5:boxborderw=10" -c:a copy text.mp4
```

| オプション | 内容 |
|---|---|
| `text` | 描く文字 |
| `fontsize` | 文字の大きさ |
| `fontcolor` | 文字の色。`white@0.8` のように `@` で不透明度を付けられる |
| `x`、`y` | 文字を置く位置。左上が原点 |
| `box` | 1 にすると、文字の後ろに背景を敷く |
| `boxcolor` | 背景の色 |
| `boxborderw` | 文字と背景の端との間隔 |

位置には式を書ける。`w` と `h` が映像の幅と高さ、`tw` と `th` が描く文字の幅と高さである。中央に置くなら `x=(w-tw)/2:y=(h-th)/2`、右下に置くなら `x=w-tw-40:y=h-th-40` と書く。

`drawtext` は、FFmpeg を libfreetype と libharfbuzz を有効にしてビルドしたときだけ使える。`ffmpeg -filters` の一覧に `drawtext` がなければ、手元の `ffmpeg` には入っていない。

### フォントを選ぶ

フォントは `font` に名前を書くか、`fontfile` にフォントファイルのパスを書いて選ぶ。名前で選べるのは、libfontconfig が有効なビルドだけである。

**日本語を描くときは、日本語の字形を持つフォントを指定する。** 既定のフォントに日本語の字形がなければ、文字は四角い記号になる。

```console
$ ffmpeg -v error -i input.mp4 -vf "drawtext=text=こんにちは:font=Noto Sans CJK JP:fontsize=64:fontcolor=white:x=40:y=40" -t 2 -an japanese.mp4
```

### 時刻を表示する

`text` の中の `%{...}` はフレームごとに値に置き換えられる。`%{pts\:hms}` は、そのフレームの時刻を `時:分:秒.ミリ秒` の形で表示する。

```console
$ ffmpeg -v error -i input.mp4 -vf "drawtext=text='%{pts\:hms}':fontsize=48:fontcolor=white:x=w-tw-40:y=h-th-40:box=1:boxcolor=black@0.5" -c:a copy timecode.mp4
```

![右下に時刻が描き込まれた映像](../images/drawtext-result.png)

`pts` と `hms` のあいだの `:` はフィルターのオプションの区切りと読まれないように `\:` と書く。`%{n}` と書けば、フレームの番号になる。

文字に `:` や `'` や `%` を含めたいときは、引用符と `\` の重ね方がややこしくなる。そういうときは、文字をファイルに書いて `textfile` で読ませるのが確実である。

## `subtitles`: 字幕ファイルを焼き込む

`subtitles` は、字幕ファイルを読んで、時刻に合わせて映像に描く。FFmpeg を libass を有効にしてビルドしたときに使える。例の `subs.srt` には 1 秒から 4 秒と、5 秒から 9 秒の二つの字幕が入っている。

```console
$ ffmpeg -v error -i input.mp4 -vf subtitles=subs.srt -c:a copy burned.mp4
```

SRT のほかに、ASS や WebVTT も読める。動画ファイルを渡せば、その中の字幕ストリームを使う。`movie.mkv` に入っている字幕を焼き込むなら、次のように書く。

```console
$ ffmpeg -v error -i movie.mkv -vf subtitles=movie.mkv -map 0:v -map 0:a:0 -c:a copy burned2.mp4
```

入力と `subtitles` の両方に同じファイル名を書いているのは、フィルターが字幕を自分で読み直すためである。字幕ストリームが複数あるときは、`subtitles=movie.mkv:si=1` のように `si` で番号を選ぶ。

### 見た目を変える

SRT は文字と時刻だけを持つ形式なので、見た目は `subtitles` の既定になる。`force_style` に、ASS のスタイルの項目を `名前=値` の形で `,` で区切って渡すと、見た目を変えられる。

```console
$ ffmpeg -v error -i input.mp4 -vf "subtitles=subs.srt:force_style='FontName=Noto Sans CJK JP,FontSize=28,BorderStyle=3,OutlineColour=&H80000000'" -c:a copy styled.mp4
```

![下部に、半透明の背景を敷いた字幕が焼き込まれた映像](../images/subtitles-result.png)

| 項目 | 内容 |
|---|---|
| `FontName` | フォントの名前 |
| `FontSize` | 文字の大きさ |
| `PrimaryColour` | 文字の色 |
| `OutlineColour` | 縁取りの色。`BorderStyle=3` のときは背景の色 |
| `BorderStyle` | 1 は縁取り、3 は背景を敷く |
| `MarginV` | 下端からの間隔 |

色は `&HAABBGGRR` の形で書く。先頭の二桁が透明度（00 が不透明）で、続く色は青、緑、赤の順である。`&H80000000` は半透明の黒になる。

### 切り出しと組み合わせるとき

**`-ss` を入力の側に書いて切り出すと、字幕の時刻がずれる。** 入力の `-ss` は映像の時刻を 0 から数え直すが、`subtitles` フィルターは字幕ファイルを先頭から読む。5 秒めから切り出した映像に、0 秒めからの字幕が載ることになる。

```console
$ ffmpeg -v error -ss 5 -i input.mp4 -vf subtitles=subs.srt -t 3 -an shifted.mp4
```

この例では 5 秒から 8 秒の映像に、1 秒から 4 秒に出るはずの「こんにちは。」が表示される。字幕を焼き込みながら切り出すときは、`-ss` を出力の側に書く。出力の `-ss` はフィルターを通したあとのフレームを捨てるので、映像と字幕の時刻がそろったまま切り出される。

```console
$ ffmpeg -v error -i input.mp4 -vf subtitles=subs.srt -ss 5 -t 3 -an synced.mp4
```

字幕を焼き込まずに、切り替えられるストリームとして入れる方法は、[「`-c:s`: 字幕を入れる・取り出す」](../meta/subtitles.md)で説明する。
