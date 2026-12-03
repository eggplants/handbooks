# ストリーム指定子: `-c:v` の `:v` を読む

`-c:v`、`-b:a`、`-metadata:s:a:0`。`ffmpeg` のオプションには、コロンに続けて短い文字が付いていることが多い。オプションの名前の一部に見えるが、そうではない。コロンから後ろはそのオプションをどのストリームにかけるかを指定している。この部分をストリーム指定子と呼ぶ。

`-c:v libx264` は、オプション `-c` に指定子 `v` を付けたもので、「映像のストリームのエンコーダーを libx264 にする」と読む。指定子を付けない `-c copy` はすべてのストリームにかかる。

## 指定子の形

| 指定子 | 選ばれるストリーム |
|---|---|
| なし | すべて |
| `v` | 映像すべて |
| `a` | 音声すべて |
| `s` | 字幕すべて |
| `1` | 番号が 1 のストリーム |
| `a:1` | 音声のうち 2 番め |
| `m:language:eng` | メタデータの `language` が `eng` のもの |

番号はどれも 0 から数える。`a:1` の `1` は音声だけを数えた番号である。`movie.mkv` で確かめると、次のようになる。

```console
$ ffprobe -v error -show_entries stream=index,codec_type,codec_name:stream_tags=language -of csv=p=0 movie.mkv
0,h264,video
1,aac,audio,jpn
2,aac,audio,eng
3,ass,subtitle,jpn
```

英語の音声は全体では 2 番だが、音声の中では 1 番である。指定子 `2` と `a:1` は同じストリームを選ぶ。全体の番号は入力によって変わるので、`a:1` のように種類を付けて数えるほうが、ほかのファイルにも使い回しやすい。

`ffprobe` にも同じ指定子が使える。`-select_streams` に渡すと、選んだストリームだけを表示する。

```console
$ ffprobe -v error -select_streams a:1 -show_entries stream=index,codec_name:stream_tags=language -of csv=p=0 movie.mkv
2,aac,eng
```

## 後ろに書いた指定が勝つ

同じオプションを指定子を変えて何度も書くと、ストリームごとに、当てはまるもののうち最後に書いたものが使われる。「全体はコピー、ただし 2 番めの音声だけは Opus にする」は、次のように書ける。

```console
$ ffmpeg -v error -i movie.mkv -map 0 -c copy -c:a:1 libopus mixed.mkv
$ ffprobe -v error -show_entries stream=index,codec_type,codec_name:stream_tags=language -of csv=p=0 mixed.mkv
0,h264,video
1,aac,audio,jpn
2,opus,audio,eng
3,ass,subtitle,jpn
```

`-c copy` はすべてのストリームに当てはまり、`-c:a:1 libopus` は英語の音声にだけ当てはまる。英語の音声には両方が当てはまるので、後ろに書いた `libopus` が使われた。順番を逆にして `-c:a:1 libopus -c copy` と書くと、`-c copy` が最後になり、すべてがコピーされる。

**出力のオプションの指定子は出力のストリームを数える。** `-c:a:1` の `1` は出力に入る音声の 2 番めであって、入力の音声の 2 番めではない。`-map` で順番を入れ替えたり一部だけを選んだりしたときは、選んだあとの並びで数える。

## 指定子を付けられるオプション

指定子を付けられるのは、ストリームごとに値を持てるオプションである。よく使うものを挙げる。

| オプション | 内容 |
|---|---|
| `-c` | エンコーダー、または `copy` |
| `-b` | ビットレート。`-b:v 2M`、`-b:a 128k` |
| `-q` | 品質。意味はエンコーダーごとに違う |
| `-filter` | フィルター。`-filter:v` は `-vf`、`-filter:a` は `-af` と書ける |
| `-frames` | 書き出すフレーム数。`-frames:v 1` |
| `-metadata` | メタデータ。`-metadata:s:a:0` のように、`s:` に続けて指定子を書く |
| `-disposition` | 既定のストリームなどの印 |

`-metadata` だけは書き方が少し違う。`-metadata title=...` はファイル全体に、`-metadata:s:a:0 language=jpn` は最初の音声ストリームにかかる。`s:` は「ストリームの」という意味で、字幕の `s` とは別のものである。詳しくは[「`-metadata` / `-map_metadata` / `-disposition`: タグを書き換える」](../meta/metadata.md)で説明する。

`-vcodec`、`-acodec`、`-vf`、`-af`、`-vframes` といった古い書き方も残っていて、それぞれ `-c:v`、`-c:a`、`-filter:v`、`-filter:a`、`-frames:v` と同じ意味である。本書は `-c:v`、`-c:a`、`-vf`、`-af`、`-frames:v` を使う。
