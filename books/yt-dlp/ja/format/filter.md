# `-f` のフィルター: 条件で形式を絞る

「1080p は要らない」「AV1 は手元の機器で再生できない」のように、候補から外したい形式があるときは、セレクタの名前のあとに `[...]` で条件を書く。条件に合わない形式はその名前の候補から外れる。

```console
$ yt-dlp -f 'bv*[height<=480]+ba/b[height<=480]' -O "%(format_id)s %(resolution)s %(ext)s" 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
397+251 854x480 webm
```

`bv*[height<=480]` は、高さが 480 以下の、映像を含む形式のうち最良のものを選ぶ。`[` や `<` はシェルにとって特別な文字なので、セレクタ全体を引用符で囲む。

## 数値の条件

数値のフィールドは `<`、`<=`、`>`、`>=`、`=`、`!=` で比べる。

| フィールド | 内容 |
|---|---|
| `height`、`width` | 映像の高さと幅 |
| `fps` | フレームレート |
| `filesize` | ファイルサイズ。サイトが正確な値を示しているときだけ |
| `filesize_approx` | ファイルサイズの概算 |
| `tbr`、`vbr`、`abr` | 全体、映像、音声の平均ビットレート（kbps） |
| `asr` | 音声のサンプリング周波数（Hz） |
| `audio_channels` | 音声のチャンネル数 |

サイズには `10M` や `500k` のような単位を付けられる。

## 文字列の条件

文字列のフィールドは次の演算子で比べる。

| 演算子 | 意味 |
|---|---|
| `=` | 等しい |
| `^=` | で始まる |
| `$=` | で終わる |
| `*=` | を含む |
| `~=` | 正規表現に合う |

演算子の前に `!` を付けると、条件が逆になる（`!*=` は「を含まない」）。比べられるフィールドは `ext`、`vcodec`、`acodec`、`container`、`protocol`、`language`、`format_id`、`format_note`、`resolution` などである。`-F` の表に出る値を、そのまま条件に使える。

```console
$ yt-dlp -f 'bv[vcodec^=avc1]+ba[ext=m4a]' -O "%(format_id)s %(resolution)s %(ext)s" 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
137+140 1920x1080 mp4
```

H.264 の映像（`vcodec` が `avc1` で始まる）と、`m4a` の音声を選んでいる。条件は `[height<=720][vcodec^=avc1]` のように続けて書ける。条件を続けると、すべてを満たす形式だけが残る。

値に空白や `._-` 以外の記号が含まれるときは、値を引用符で囲む。

## 値が分からない形式

サイトがその値を示していない形式がある。**値の分からない形式は条件に合わないものとして外される。** これが思わぬエラーの原因になる。

```console
$ yt-dlp -f 'b[filesize<10M]' -O "%(format_id)s %(resolution)s %(ext)s" 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
ERROR: [youtube] SkVqJ1SGeL0: Requested format is not available. Use --list-formats for a list of available formats
```

`18` のファイルサイズは約 6.4 MiB で、10 MiB より小さい。それでも選ばれないのは、`18` には概算のサイズしかなく、`filesize` の値がないからである。`-F` の表で、サイズの前に `≈` や `~` が付いている形式がこれにあたる。

演算子のあとに `?` を付けると、値の分からない形式を残す。

```console
$ yt-dlp -f 'b[filesize<?10M]' -O "%(format_id)s %(resolution)s %(ext)s" 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
18 640x360 mp4
```

`<?` は「10 MiB より小さいか、サイズが分からない」という条件になる。サイズが分からないまま通してしまうので、大きさを確実に抑えたいときには向かない。そういうときは、条件で外すのではなく、`-S` で小さいものを優先する（[「`-S`: 「最良」の基準を並べ替える」](sort.md)）。

## 条件に合う形式をすべて取る

フィルターは `all` にも付けられる。次の例は `https` で取得できる音声だけの形式をすべて選ぶ。

```console
$ yt-dlp -f 'all[vcodec=none][protocol=https]' -O "%(format_id)s %(resolution)s %(ext)s" 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
251 audio only webm
140 audio only m4a
251-drc audio only webm
140-drc audio only m4a
250 audio only webm
249 audio only webm
139 audio only m4a
250-drc audio only webm
249-drc audio only webm
139-drc audio only m4a
```

映像のない形式は `vcodec` の値が `none` になる。同じように、音声のない形式は `acodec` が `none` である。`bv` は `b*[acodec=none]`、`ba` は `b*[vcodec=none]` と同じ意味になる。

## フィルターと `/` を組み合わせる

条件に合う形式がなければエラーになるので、フィルターを使うセレクタには、`/` で条件のゆるい候補を続けておく。

```console
$ yt-dlp -f 'bv*[height<=480]+ba/b[height<=480]/wv*+ba/w' 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
```

480p 以下がなければ、いちばん低い画質を選ぶ。こうした「なければ近いもの」という希望は、次のページの `-S` のほうが短く書ける。
