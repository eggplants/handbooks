# `--alias` / `-t`: オプションの組に名前を付ける

設定ファイルに書いたオプションは、すべての実行に適用される。しかし「音楽のときだけ」「小さく取りたいときだけ」使いたい組み合わせもある。用途ごとに設定ファイルを分けて `--config-locations` で読ませる方法もあるが、もっと手軽なのは、オプションの組に名前を付けて、新しいオプションとして使えるようにすることである。

## `--alias`: 自分のオプションを作る

`--alias` は、名前と、展開されるオプションの文字列の二つを引数に取る。

```console
$ yt-dlp --alias 'small,-s' '-S +size,+br -o %(id)s.%(ext)s' --small --print filename --print format_id 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
SkVqJ1SGeL0.mp4
160+139-drc
```

`--small` という新しいオプションを作り、同じ行でそれを使っている。`--small` は `-S +size,+br -o %(id)s.%(ext)s` に展開された。

名前は `,` で区切って複数書ける。`-` で始まらない名前には `--` が付くので、`small` は `--small` になる。上の例では短い形の `-s` も一緒に定義した。

**既存のオプションと同じ名前を付けると、もとのオプションが使えなくなる。** 上の例の `-s` はもともと `--simulate` の短い形である。実際に使うときは、ほかと重ならない名前を選ぶ。

`--alias` は、設定ファイルに書いておくのがふつうである。

```sh
# ~/.config/yt-dlp/config に書く
--alias small "-S +size,+br"
--alias music "-x --audio-format mp3 --embed-metadata --embed-thumbnail"
```

定義したエイリアスは `--help` の出力の終わり近くに一覧される。

```console
$ yt-dlp --alias small '-S +size,+br' --help | grep -A1 'Aliases:'
  Aliases:
    --small                         -S +size,+br
--
  Preset Aliases:
    Predefined aliases for convenience and ease of use. Note that future
```

## 引数を取るエイリアス

展開される文字列に `{0}` と書くと、エイリアスが引数を取るようになる。`{0}` のところに、渡した値が入る。

```sh
# ~/.config/yt-dlp/config に書く
--alias mp3-quality,-Q "-x --audio-format mp3 --audio-quality {0}"
```

これで `-Q 2` は `-x --audio-format mp3 --audio-quality 2` に展開される。書式は Python の `str.format` のもので、`{0}` を複数の場所に書けば、同じ値がそれぞれに入る。

エイリアスの中で別のエイリアスを使うこともできる。互いを呼び合って終わらなくなるのを防ぐため、一つのエイリアスが展開されるのは 100 回までに制限されている。

## `-t`: 用意されたプリセット

`-t`（`--preset-alias`）は、yt-dlp にあらかじめ用意されたエイリアスを使う。[「`-x` / `-t`: 音声だけを取り出す」](../basics/audio.md)で使った `-t mp3` がこれである。それぞれの展開は次のとおり。

`-t mp3`

```text
-f 'ba[acodec^=mp3]/ba/b' -x --audio-format mp3
```

`-t aac`

```text
-f 'ba[acodec^=aac]/ba[acodec^=mp4a.40.]/ba/b' -x --audio-format aac
```

`-t mp4`

```text
--merge-output-format mp4 --remux-video mp4 -S vcodec:h264,lang,quality,res,fps,hdr:12,acodec:aac
```

`-t mkv`

```text
--merge-output-format mkv --remux-video mkv
```

`-t sleep`

```text
--sleep-subtitles 5 --sleep-requests 0.75 --sleep-interval 10 --max-sleep-interval 20
```

`-t mp3` と `-t aac` は、目的のコーデックの音声がサイトにあればそれを選ぶ。圧縮し直さずに済むからである。なければ最良の音声を選んで変換する。

`-t mp4` の `-S` は既定の並び順の先頭に `vcodec:h264` を置き、末尾に `acodec:aac` を置いた形になっている。解像度より前にあるのは映像のコーデックだけなので、解像度が犠牲にならない（[「`-S`: 「最良」の基準を並べ替える」](../format/sort.md)）。

`-t` は複数回書ける。`-t mp4 -t sleep` のように組み合わせてよい。

プリセットは展開されたあと、ふつうのオプションと同じに扱われる。`-t mp4 -S res:720` と書けば、H.264 と AAC の `mp4` で、720p までに抑えられる。

```console
$ yt-dlp -t mp4 -S res:720 -O '%(format_id)s %(resolution)s %(ext)s' 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
136+140 1280x720 mp4
```

あとに書いた `-S` が前に足されるので、並べ替えでは解像度が H.264 より優先される。
