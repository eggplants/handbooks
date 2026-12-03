# `--embed-thumbnail` / `--embed-metadata`: サムネイルとタグを埋め込む

ダウンロードした動画をメディアプレーヤーのライブラリに入れると、題名の欄にファイル名がそのまま出て、アイコンは真っ黒、ということがある。プレーヤーはファイルの中のタグとカバー画像を見るからである。yt-dlp は抽出で得た情報をタグとして書き込み、サムネイルをカバー画像として埋め込める。

## まとめて埋め込む

字幕、サムネイル、タグの三つを一度に埋め込む。

```console
$ yt-dlp -f 18 --embed-subs --sub-langs en,es --embed-thumbnail --embed-metadata 'https://www.youtube.com/watch?v=_cMxraX_5RE'
...
[info] Downloading video thumbnail 44 ...
[info] Writing video thumbnail 44 to: Sprite Fright - Blender Open Movie [_cMxraX_5RE].webp
...
[download] Destination: Sprite Fright - Blender Open Movie [_cMxraX_5RE].mp4
[download] 100% of   23.82MiB in 00:00:00 at 31.29MiB/s
[EmbedSubtitle] Embedding subtitles in "Sprite Fright - Blender Open Movie [_cMxraX_5RE].mp4"
...
[Metadata] Adding metadata to "Sprite Fright - Blender Open Movie [_cMxraX_5RE].mp4"
[ThumbnailsConvertor] Converting thumbnail "Sprite Fright - Blender Open Movie [_cMxraX_5RE].webp" to png
[EmbedThumbnail] mutagen: Adding thumbnail to "Sprite Fright - Blender Open Movie [_cMxraX_5RE].mp4"
$ ls
Sprite Fright - Blender Open Movie [_cMxraX_5RE].mp4
```

残るのは動画ファイル一つである。中身を ffprobe で確かめる。

```console
$ ffprobe -v error -show_entries stream=index,codec_type,codec_name:stream_tags=language:stream_disposition=attached_pic -of compact *.mp4
stream|index=0|codec_name=h264|codec_type=video|disposition:attached_pic=0|tag:language=eng
stream|index=1|codec_name=aac|codec_type=audio|disposition:attached_pic=0|tag:language=eng
stream|index=2|codec_name=mov_text|codec_type=subtitle|disposition:attached_pic=0|tag:language=eng
stream|index=3|codec_name=mov_text|codec_type=subtitle|disposition:attached_pic=0|tag:language=spa
stream|index=4|codec_name=bin_data|codec_type=data|disposition:attached_pic=0|tag:language=eng
stream|index=5|codec_name=png|codec_type=video|disposition:attached_pic=1
```

映像と音声のほかに、英語とスペイン語の字幕（2 と 3）、チャプターの情報（4）、カバー画像（5）が入っている。

## `--embed-metadata`: タグを書き込む

`--embed-metadata` は、動画の情報をファイルのタグに書き込む。

```console
$ ffprobe -v error -show_entries format_tags=title,artist,date,comment -of default=nw=1 *.mp4
TAG:title=Sprite Fright - Blender Open Movie
TAG:artist=Blender Studio
TAG:date=20211029
TAG:comment=https://www.youtube.com/watch?v=_cMxraX_5RE
```

どのフィールドがどのタグになるかは決まっている。主なものを挙げる。

| タグ | もとになるフィールド |
|---|---|
| `title` | `track`、なければ `title` |
| `date` | `upload_date` |
| `description`、`synopsis` | `description` |
| `purl`、`comment` | `webpage_url` |
| `artist` | `artist`、`creator`、`uploader`、`uploader_id` のうち最初に値のあるもの |
| `genre` | `genre`、`categories`、`tags` のうち最初に値のあるもの |
| `album` | `album`、なければ `series` |
| `track` | `track_number` |

`comment` に動画の URL が入るので、あとからファイルの出どころをたどれる。書き込めるタグの種類はコンテナによって違い、受け付けられないタグは捨てられる。

**`--embed-metadata` はチャプターも埋め込む。** 動画にチャプターがあれば、プレーヤーのシークバーにチャプターの区切りが出る。チャプターだけを埋め込むなら `--embed-chapters` を使い、タグは入れてチャプターは入れないなら `--embed-metadata --no-embed-chapters` と書く。

`mkv` のファイルでは `--embed-info-json` で info.json の全体を添付ファイルとして埋め込める。

書き込まれる値を変えたいときは、[「`--parse-metadata` / `--replace-in-metadata`: メタデータを書き換える」](parse.md)を読む。

## `--embed-thumbnail`: サムネイルをカバー画像にする

`--embed-thumbnail` は、サムネイルをダウンロードして、カバー画像として埋め込む。上の出力では、`webp` のサムネイルが `png` に変換されてから埋め込まれている。`mp4` に入れられる画像の形式が限られているためで、変換は自動で行われる。

埋め込みに使う道具はコンテナによって違う。`mp4` や `m4a` には mutagen、`mkv` や `mp3` には ffmpeg が使われる。公式の実行ファイルには mutagen が入っている。

音声ファイルにも埋め込める。`-x` と組み合わせれば、音楽プレーヤーでジャケットとして表示される（[「再生リストをタグ付きの音声ファイルにする」](../recipes/music.md)）。

## `--write-thumbnail`: サムネイルをファイルに書き出す

`--write-thumbnail` は、サムネイルを画像ファイルとして書き出す。サイトは一つの動画に大きさの違う何枚ものサムネイルを用意していて、yt-dlp はそのなかでいちばん大きいものを選ぶ。選べるサムネイルは `--list-thumbnails` で一覧できる。

```console
$ yt-dlp --list-thumbnails 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
...
[info] Available thumbnails for SkVqJ1SGeL0:
ID Width   Height  URL
0  unknown unknown https://i.ytimg.com/vi/SkVqJ1SGeL0/3.jpg
1  unknown unknown https://i.ytimg.com/vi_webp/SkVqJ1SGeL0/3.webp
...
40 1280    720     https://i.ytimg.com/vi/SkVqJ1SGeL0/maxresdefault.jpg
41 1920    1080    https://i.ytimg.com/vi_webp/SkVqJ1SGeL0/maxresdefault.webp
```

書き出されるのはいちばん下の `41` である。すべて書き出すなら `--write-all-thumbnails` を付ける。

YouTube のサムネイルは `webp` であることが多い。`jpg` や `png` で欲しいときは、`--convert-thumbnails jpg` で変換する。
