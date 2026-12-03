# `-S`: 「最良」の基準を並べ替える

フィルターは条件に合わない形式を外すので、合う形式が一つもないとエラーになる。「480p が欲しい。なければ近いものでよい」という希望を `-f` で書くと、`/` で候補を並べた長いセレクタになる。`-S`（`--format-sort`）は外すのではなく、順位を付け直す。どの動画にも必ず一位があるので、エラーにならない。

```console
$ yt-dlp -S res:480 -O "%(format_id)s %(resolution)s %(ext)s" 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
397+251 854x480 webm
```

`-f` は付けていないので、セレクタは既定の `bv*+ba/b` のままである。変わったのは「いちばんよい」の意味で、`bv*` が選ぶ映像が 1080p から 480p になった。

## 並べ替えの書き方

`-S` には並べ替えに使うフィールドを `,` で区切って渡す。左にあるフィールドほど優先される。書き方は四つある。

| 書き方 | 意味 |
|---|---|
| `res` | 大きいほどよい |
| `+res` | 小さいほどよい |
| `res:480` | 480 以下でいちばん大きいものがよい。480 以下がなければ、いちばん小さいもの |
| `filesize~50M` | 50 MiB にいちばん近いものがよい |

主なフィールドは次のとおりである。

| フィールド | 内容 |
|---|---|
| `res` | 解像度。縦と横の短いほうで比べるので、縦長の動画でも正しく働く |
| `height`、`width` | 映像の高さと幅 |
| `fps` | フレームレート |
| `vcodec` | 映像のコーデック。`av01` > `vp9.2` > `vp9` > `h265` > `h264` > `vp8` の順 |
| `acodec` | 音声のコーデック。`flac` > `wav` > `opus` > `vorbis` > `aac` > `mp4a` > `mp3` の順 |
| `codec` | `vcodec,acodec` と同じ |
| `vext`、`aext` | 映像と音声の拡張子。`mp4` > `mov` > `webm`、`m4a` > `aac` > `mp3` の順 |
| `ext` | `vext,aext` と同じ |
| `size` | ファイルサイズ。正確な値がなければ概算を使う |
| `br` | ビットレート |
| `proto` | 取得の方法。`https` > `http` > `m3u8` > DASH の順 |
| `lang` | 言語。もとの言語の音声が、吹き替えや音声解説より優先される |
| `hdr` | ダイナミックレンジ |

## 既定の順番

`-S` を付けないときの順番は次のとおりである。

```text
lang,quality,res,fps,hdr:12,vcodec,channels,acodec,size,br,asr,proto,ext,hasaud,source,id
```

解像度が同じならフレームレート、それも同じならコーデック、と比べていく。ビットレートやサイズより先に、解像度とコーデックを見るのが特徴である。最初の例で 1080p の三つの形式から AV1 の `399` が選ばれたのは、`vcodec` の順位が AV1、VP9、H.264 の順だからである。

`-S` で渡したフィールドはこの並びの先頭に足される。`-S res:480` は、`res:480` をいちばん優先し、残りは既定の順番で比べる、という意味になる。

## よく使う指定

なるべく小さいファイルにする。

```console
$ yt-dlp -S +size,+br -O "%(format_id)s %(resolution)s %(ext)s" 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
160+139-drc 256x144 mp4
```

`mp4` と `m4a` を優先する。解像度は既定のまま高いものが選ばれる。

```console
$ yt-dlp -S ext -O "%(format_id)s %(resolution)s %(ext)s" 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
399+140 1920x1080 mp4
```

720p までで、同じ解像度ならフレームレートの高いものにする。

```console
$ yt-dlp -S res:720,fps 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
```

## コーデックを優先するときの落とし穴

古い機器でも再生できるよう、H.264 の映像を優先したいとする。`-S codec:h264` と書くと、結果は 360p になる。

```console
$ yt-dlp -S codec:h264 -O "%(format_id)s %(resolution)s %(ext)s" 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
18 640x360 mp4
```

**`-S` で渡したフィールドは解像度より優先される。** `codec` は `vcodec,acodec` と同じなので、音声のコーデックも解像度より先に比べられる。映像だけの形式は音声のコーデックを持たないので、この比較で、音声を含む 360p の `18` に負ける。

映像のコーデックだけを指定するか、音声のコーデックを解像度のあとに置けば、1080p の H.264 が選ばれる。

```console
$ yt-dlp -S vcodec:h264,res,acodec:aac -O "%(format_id)s %(resolution)s %(ext)s" 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
137+140 1920x1080 mp4
```

プリセットの `-t mp4` も `vcodec:h264` のあとに解像度を置き、`acodec:aac` を最後にしている（[「`--alias` / `-t`: オプションの組に名前を付ける」](../config/alias.md)）。

## `-S` を重ねる

`-S` を複数回書くと、あとに書いたものが前に足される。`-S res:720 -S vcodec:h264` は `-S vcodec:h264,res:720` と同じになる。設定ファイルに `-S` を書いてあるとき、コマンドラインの `-S` は設定ファイルの指定より優先される。設定ファイルの指定を捨てて既定の順番に戻すには、`--format-sort-reset` を付ける。

## 並び順を確かめる

`-F` の表はいまの基準で悪いものから順に並ぶ。`-S` を付けて `-F` を実行すれば、基準を変えた結果の並びを確かめられる。いちばん下の行が `b*` で選ばれる形式である。

```console
$ yt-dlp -S +size -F 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
```
