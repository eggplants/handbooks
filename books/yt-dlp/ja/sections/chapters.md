# `--split-chapters` / `--remove-chapters`: チャプターで分ける、削る

講義の動画やアルバムをまるごと収めた動画には、チャプターが付いていることが多い。チャプターは動画の時間軸に付けた見出しである。yt-dlp はサイトのチャプターを読み取っていて、これを使って動画を分けたり、特定のチャプターを取り除いたりできる。

## `--split-chapters`: チャプターごとのファイルにする

`--split-chapters` は、動画をダウンロードしたあと、チャプターごとのファイルに分ける。

```console
$ yt-dlp -f 18 --split-chapters 'https://www.youtube.com/watch?v=_cMxraX_5RE'
...
[info] _cMxraX_5RE: Downloading 1 format(s): 18
[download] Sleeping 5.00 seconds as required by the site...
[download] Destination: Sprite Fright - Blender Open Movie [_cMxraX_5RE].mp4
[download] 100% of   23.82MiB in 00:00:00 at 24.62MiB/s
[SplitChapters] Splitting video by chapters; 7 chapters found
[SplitChapters] Chapter 001; Destination: Sprite Fright - Blender Open Movie - 001 Arrival at the forest [_cMxraX_5RE].mp4
[SplitChapters] Chapter 002; Destination: Sprite Fright - Blender Open Movie - 002 Campsite disruption [_cMxraX_5RE].mp4
[SplitChapters] Chapter 003; Destination: Sprite Fright - Blender Open Movie - 003 Discovery of the sprites [_cMxraX_5RE].mp4
[SplitChapters] Chapter 004; Destination: Sprite Fright - Blender Open Movie - 004 Forest defenders appear [_cMxraX_5RE].mp4
[SplitChapters] Chapter 005; Destination: Sprite Fright - Blender Open Movie - 005 Nature fights back [_cMxraX_5RE].mp4
[SplitChapters] Chapter 006; Destination: Sprite Fright - Blender Open Movie - 006 Restoring balance [_cMxraX_5RE].mp4
[SplitChapters] Chapter 007; Destination: Sprite Fright - Blender Open Movie - 007 Credits [_cMxraX_5RE].mp4
```

チャプターごとのファイルは `題名 - 番号 チャプターの題名 [ID].拡張子` という名前になる。**分ける前の全体のファイルも、消されずに残る。**

```console
$ ls
Sprite Fright - Blender Open Movie - 001 Arrival at the forest [_cMxraX_5RE].mp4
Sprite Fright - Blender Open Movie - 002 Campsite disruption [_cMxraX_5RE].mp4
...
Sprite Fright - Blender Open Movie - 007 Credits [_cMxraX_5RE].mp4
Sprite Fright - Blender Open Movie [_cMxraX_5RE].mp4
```

全体のファイルが要らないときは、`--exec` で後始末をするか、あとで手で消す。

チャプターごとのファイルの名前は出力テンプレートの `chapter:` で変えられる。使えるフィールドは `section_number`、`section_title`、`section_start`、`section_end` である。

```console
$ yt-dlp --split-chapters -o 'chapter:%(title)s/%(section_number)02d %(section_title)s.%(ext)s' URL
```

アルバムをまるごと収めた動画なら、`-x` と組み合わせて、曲ごとの音声ファイルにできる。

`--download-sections` と違い、`--split-chapters` は全体をダウンロードしてから分ける。一つのチャプターだけが欲しいなら、[「動画の一部を扱う」](README.md)の `--download-sections` のほうが通信量が少ない。

チャプターのない動画では `[SplitChapters] Chapter information is unavailable` と表示され、ファイルは分けられない。

## `--remove-chapters`: チャプターを取り除く

`--remove-chapters` は、題名が正規表現に合うチャプターを、動画から切り取る。

```console
$ yt-dlp -f 18 --remove-chapters 'Credits' 'https://www.youtube.com/watch?v=_cMxraX_5RE'
...
[info] _cMxraX_5RE: Downloading 1 format(s): 18
[download] Sleeping 4.00 seconds as required by the site...
[download] Destination: Sprite Fright - Blender Open Movie [_cMxraX_5RE].mp4
[download] 100% of   23.82MiB in 00:00:00 at 37.11MiB/s
[ModifyChapters] Removing chapters from Sprite Fright - Blender Open Movie [_cMxraX_5RE].mp4
Deleting original file Sprite Fright - Blender Open Movie [_cMxraX_5RE].uncut.mp4 (pass -k to keep)
```

最後の `Credits` のチャプターが取り除かれ、残りがつながった一本の動画になる。切る前の動画は `.uncut` を挟んだ名前でいったん残され、処理が終わると消される。

切れ目がキーフレームの位置に寄ることは `--download-sections` と同じで、正確に切るには `--force-keyframes-at-cuts` を付ける。複数回書けば、合ったチャプターがすべて取り除かれる。

## 時間での指定は働かない

ヘルプには、`--remove-chapters` の書き方は `--download-sections` と同じだとある。`*開始-終了` と書けば時間で指定できるはずだが、本書の対象バージョンでは二つの不具合がある。

**時間だけを指定すると、何も取り除かれない。** エラーも警告も出ず、動画は 630 秒のままになる。

```console
$ yt-dlp -f 18 --remove-chapters '*0:00-0:10' 'https://www.youtube.com/watch?v=_cMxraX_5RE'
...
[info] _cMxraX_5RE: Downloading 1 format(s): 18
[download] Destination: Sprite Fright - Blender Open Movie [_cMxraX_5RE].mp4
[download] 100% of   23.82MiB in 00:00:00 at 29.80MiB/s
$ ffprobe -v error -show_entries format=duration -of csv=p=0 *.mp4
629.841270
```

`[ModifyChapters]` の行がなく、取り除く処理そのものが動いていない。チャプターの名前での指定と一緒に書くと、今度は起動の時点で例外になる。

```console
$ yt-dlp -f 18 --remove-chapters 'Credits' --remove-chapters '*0:00-0:10' 'https://www.youtube.com/watch?v=_cMxraX_5RE' 2>&1 | tail -1
TypeError: cannot use 'list' as a set element (unhashable type: 'list')
```

時間で指定した区間を取り除きたいときは、いったんダウンロードしてから ffmpeg で切るか、残したい区間を `--download-sections` で取得する。

## チャプターを埋め込む

分けたり削ったりせず、チャプターを動画ファイルの中に残しておきたいときは、`--embed-chapters` を使う（[「`--embed-thumbnail` / `--embed-metadata`: サムネイルとタグを埋め込む」](../meta/embed.md)）。チャプターに対応したプレーヤーで、シークバーに区切りが出る。

`--remove-chapters` と一緒に付けると、取り除いたあとの時間に合わせてずらしたチャプターが埋め込まれる。

```console
$ yt-dlp -f 18 --remove-chapters 'Campsite' --embed-chapters 'https://www.youtube.com/watch?v=_cMxraX_5RE'
...
[ModifyChapters] Removing chapters from Sprite Fright - Blender Open Movie [_cMxraX_5RE].mp4
Deleting original file Sprite Fright - Blender Open Movie [_cMxraX_5RE].uncut.mp4 (pass -k to keep)
[Metadata] Adding metadata to "Sprite Fright - Blender Open Movie [_cMxraX_5RE].mp4"
$ ffprobe -v error -show_entries chapter=start_time,end_time:chapter_tags=title -of csv=p=0 *.mp4
0.000000,74.000000,Arrival at the forest
74.000000,116.000000,Discovery of the sprites
116.000000,181.000000,Forest defenders appear
181.000000,398.000000,Nature fights back
398.000000,474.000000,Restoring balance
474.000000,550.000000,Credits
```

80 秒あった二つめのチャプターがなくなり、以降のチャプターが 80 秒ずつ前に詰まっている。
