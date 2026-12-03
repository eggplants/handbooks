# `-f`: セレクタで形式を指定する

`-f` に渡す文字列をセレクタと呼ぶ。`-f 18` のように ID を一つ書くのがいちばん単純なセレクタだが、ID は動画ごとに違うので、ほかの動画には使い回せない。セレクタには ID を使わずに「いちばんよい映像」「いちばんよい音声」と書くための名前と、それらを組み合わせる記号がある。

## 既定のセレクタ

`-f` を付けないときのセレクタは `bv*+ba/b` である。次の二つは同じ形式を選ぶ。

```console
$ yt-dlp -O "%(format_id)s %(resolution)s %(ext)s" 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
399+251 1920x1080 webm
$ yt-dlp -f 'bv*+ba/b' -O "%(format_id)s %(resolution)s %(ext)s" 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
399+251 1920x1080 webm
```

`bv*+ba/b` は三つの名前と二つの記号でできている。読み方が分かれば、ほかのセレクタも同じ要領で読める。

## 名前: `b`、`bv`、`ba`

| 名前 | 長い名前 | 選ぶ形式 |
|---|---|---|
| `b` | `best` | 映像と音声が一つになった形式のうち、いちばんよいもの |
| `bv` | `bestvideo` | 映像だけの形式のうち、いちばんよいもの |
| `bv*` | `bestvideo*` | 映像を含む形式のうち、いちばんよいもの。音声を含んでいてもよい |
| `ba` | `bestaudio` | 音声だけの形式のうち、いちばんよいもの |
| `b*` | `best*` | 映像か音声を含む形式のうち、いちばんよいもの |

**`b` は「いちばんよい形式」ではない。** 映像と音声が一つになった形式に限った最良である。YouTube では、そうした形式は 360p の `18` しかない。

```console
$ yt-dlp -f b -O "%(format_id)s %(resolution)s %(ext)s" 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
18 640x360 mp4
```

`-f best` と書けば最高画質になりそうに見えるが、YouTube ではむしろ低い画質を選ぶ指定になる。最高画質が欲しいなら、`-f` を付けないのが正しい。

`b` を `w` に変えた `w`、`wv`、`wa`（`worst`、`worstvideo`、`worstaudio`）は、いちばん悪いものを選ぶ。ただし「いちばん悪い」形式はたいてい欲しいものではない。小さいファイルが欲しいなら、`-S +size` のように並べ替えの基準を変えるほうがよい（[「`-S`: 「最良」の基準を並べ替える」](sort.md)）。

名前のあとに `.2` を付けると二番目を選ぶ。`bv.2` は二番目によい映像だけの形式である。

## 記号: `+`、`/`、`,`

![「+」はまとめる、「/」は左から試す、「,」は別々に保存する](../images/selector-ops.svg)

`+` は、左右の形式を両方取得して一つのファイルにまとめる。`bv+ba` は、いちばんよい映像といちばんよい音声をまとめる。まとめるには ffmpeg が必要になる。

`/` は、左から順に試して、最初に見つかったものを使う。`bv*+ba/b` は、まず `bv*+ba` を試し、選べなければ `b` を使う、と読む。映像と音声が分かれていないサイトでは `bv*+ba` が成り立たないので、`b` が使われる。

```console
$ yt-dlp -f 999 -O "%(format_id)s %(resolution)s %(ext)s" 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
ERROR: [youtube] SkVqJ1SGeL0: Requested format is not available. Use --list-formats for a list of available formats
$ yt-dlp -f 999/18 -O "%(format_id)s %(resolution)s %(ext)s" 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
18 640x360 mp4
```

`999` という ID の形式はないので、一つめのコマンドはエラーになる。二つめは `/` の右の `18` に進む。再生リストのように動画ごとに選べる形式が違うときは、最後の候補に `/b` のような広い指定を置いておくと、エラーで止まる動画が減る。

`,` は、左右の形式を別々のファイルとして保存する。

```console
$ yt-dlp -f 'bv,ba' -O "%(format_id)s %(resolution)s %(ext)s" 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
399 1920x1080 mp4
251 audio only webm
```

`,` で複数の形式を取るときは、ファイル名が重ならないように、出力テンプレートに `%(format_id)s` を入れておく（`-o "%(title)s.f%(format_id)s.%(ext)s"`）。

三つの記号が混ざると、`,` がいちばん外側、次が `/`、いちばん内側が `+` になる。順番を変えるときは `( )` で囲む。`(bv*+ba/b)[height<=720]` のように、囲んだ全体にフィルターを掛けることもできる。

## 映像や音声を二本以上まとめる

`+` で三つ以上をつないでも、既定では、映像を含む形式は最初の一つ、音声を含む形式も最初の一つだけが使われる。音声を二本入れたファイルを作るには、`--audio-multistreams` を付ける。

```console
$ yt-dlp -f 'bv*+ba+ba.2' --audio-multistreams -O "%(format_id)s %(resolution)s %(ext)s" 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
399+251+140 1920x1080 mkv
```

言語の違う音声が用意されている動画で、複数の言語を一つのファイルに入れたいときに使う。映像を複数入れるなら `--video-multistreams` を付ける。

## そのほかの書き方

- `-f mp4` のように拡張子を書くと、その拡張子で、映像と音声が一つになった形式のうち最良のものを選ぶ。書けるのは `3gp`、`aac`、`flv`、`m4a`、`mp3`、`mp4`、`ogg`、`wav`、`webm` である。
- `-f all` は、すべての形式を別々に保存する。
- `-f -` は、動画ごとにセレクタを対話的に尋ねる。
