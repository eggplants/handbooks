# 動画の一部を扱う

二時間の講演のうち、必要なのは質疑の十分だけ。そういうときに全体をダウンロードしてから切り出すのは、時間も通信量も無駄になる。yt-dlp は動画の一部だけをダウンロードしたり、チャプターごとのファイルに分けたり、要らない区間を取り除いたりできる。

![一本の動画の時間軸のうち、指定した区間だけを取るか、チャプターで分けるか、一部を取り除く](../images/timeline.svg)

区間を指定する方法は三つあり、得られるものが違う。

| やりたいこと | オプション | ダウンロードする範囲 |
|---|---|---|
| 一部だけを取る | `--download-sections` | 指定した区間だけ |
| チャプターごとのファイルに分ける | `--split-chapters` | 全体 |
| 一部を取り除く | `--remove-chapters`、`--sponsorblock-remove` | 全体 |

どれも ffmpeg を使う。

## `--download-sections`: 時間で指定する

`--download-sections` に `*開始-終了` の形で時間を渡すと、その区間だけがダウンロードされる。先頭の `*` は時間で指定することを表す。

```console
$ yt-dlp -f 18 --download-sections '*1:00-1:20' 'https://www.youtube.com/watch?v=_cMxraX_5RE'
...
[info] _cMxraX_5RE: Downloading 1 format(s): 18
[info] _cMxraX_5RE: Downloading 1 time ranges: 60.0-80.0
[download] Sleeping 3.00 seconds as required by the site...
[download] Destination: Sprite Fright - Blender Open Movie [_cMxraX_5RE].mp4
...
[download] 100% of    1.00MiB in 00:00:00 at 1.66MiB/s
$ ffprobe -v error -show_entries format=duration -of csv=p=0 *.mp4
20.041992
```

10 分 30 秒の動画から 20 秒だけを取得した。ダウンロードしたのは 1 MiB で、全体の 23.82 MiB よりずっと小さい。

区間のダウンロードは ffmpeg が行う。`...` と省いた部分には ffmpeg のログが数十行出る。**このログには、動画のデータの URL がそのまま表示される。YouTube の URL には、アクセスもとの IP アドレスが含まれる。** 出力を人に見せたり、不具合の報告に貼ったりするときは、この部分を除く。

時間の書き方は次のとおりである。

| 書き方 | 区間 |
|---|---|
| `*1:00-1:20` | 1 分から 1 分 20 秒まで |
| `*90-120` | 90 秒から 120 秒まで |
| `*10:15-inf` | 10 分 15 秒から最後まで |
| `*-30-inf` | 最後の 30 秒 |
| `*from-url` | URL が示す開始と終了の時間（`?t=90` など）のあいだ |

負の時間は動画の終わりから数える。

## チャプターの名前で指定する

`*` を付けなければ、値はチャプターの題名に対する正規表現として扱われる。合ったチャプターの区間がダウンロードされる。

```console
$ yt-dlp -f 18 --download-sections 'Campsite' 'https://www.youtube.com/watch?v=_cMxraX_5RE'
...
[info] _cMxraX_5RE: Downloading 1 format(s): 18
[info] _cMxraX_5RE: Downloading 1 time ranges: 74.0-154.0
...
$ ffprobe -v error -show_entries format=duration -of csv=p=0 *.mp4
80.125000
```

`Campsite disruption` というチャプター（74 秒から 154 秒）が選ばれた。動画のチャプターは次のようにして確かめられる。

```console
$ yt-dlp --print '%(chapters.:.{start_time,title})j' 'https://www.youtube.com/watch?v=_cMxraX_5RE'
[{"start_time": 0, "title": "Arrival at the forest"}, {"start_time": 74, "title": "Campsite disruption"}, {"start_time": 154, "title": "Discovery of the sprites"}, {"start_time": 196, "title": "Forest defenders appear"}, {"start_time": 261, "title": "Nature fights back"}, {"start_time": 478, "title": "Restoring balance"}, {"start_time": 554, "title": "Credits"}]
```

## 複数の区間を取る

`--download-sections` は複数回書ける。一つの値の中で `*0:30-0:40,5:00-5:10` のように `,` で区切ってもよい。ただし、既定のファイル名のままでは、二つめ以降の区間が保存されない。

```console
$ yt-dlp -f 18 --download-sections '*0:30-0:40' --download-sections '*5:00-5:10' 'https://www.youtube.com/watch?v=_cMxraX_5RE'
...
[info] _cMxraX_5RE: Downloading 2 time ranges: 30.0-40.0, 300.0-310.0
[download] Sleeping 6.00 seconds as required by the site...
[download] Destination: Sprite Fright - Blender Open Movie [_cMxraX_5RE].mp4
...
[download] 100% of  755.23KiB in 00:00:00 at 3.16MiB/s
[download] Sprite Fright - Blender Open Movie [_cMxraX_5RE].mp4 has already been downloaded
[download] 100% of  755.23KiB
$ ls
Sprite Fright - Blender Open Movie [_cMxraX_5RE].mp4
```

**区間が違ってもファイル名は同じなので、二つめの区間は「ダウンロード済み」として飛ばされる。** エラーにはならず、ファイルは一つしかできない。

複数の区間を取るときは、出力テンプレートに区間を表すフィールドを入れる。

```console
$ yt-dlp -f 18 --download-sections '*0:30-0:40' --download-sections '*5:00-5:10' -o '%(title)s %(section_start)d-%(section_end)d.%(ext)s' 'https://www.youtube.com/watch?v=_cMxraX_5RE'
...
[download] Destination: Sprite Fright - Blender Open Movie 30-40.mp4
...
[download] Destination: Sprite Fright - Blender Open Movie 300-310.mp4
...
$ ls
Sprite Fright - Blender Open Movie 300-310.mp4
Sprite Fright - Blender Open Movie 30-40.mp4
```

区間のフィールドは `section_start`、`section_end`、`section_title`、`section_number` の四つである。チャプターの名前で選んだときは、`section_title` にチャプターの題名が入る。

## 切れ目の正確さ

動画はキーフレームと呼ばれる数秒おきの画像を基準にして圧縮されている。データを作り直さずに切れるのはキーフレームの位置だけなので、切り出した動画の始まりと終わりは、指定した時間から数秒ずれることがある。先頭の映像が一瞬止まって見えることもある。

`--force-keyframes-at-cuts` を付けると、切れ目にキーフレームができるように映像を作り直し、指定した時間どおりに切る。作り直すので時間がかかり、画質もわずかに落ちる。切れ目の正確さが要るときだけ使う。
