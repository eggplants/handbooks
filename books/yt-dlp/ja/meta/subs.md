# `--write-subs` / `--embed-subs`: 字幕を取る

字幕は、何も指定しなければダウンロードされない。取るには、字幕を書き出すか埋め込むかを決め、言語を選ぶ。YouTube では、人が付けた字幕と自動生成の字幕が別の扱いになっていて、ここでつまずきやすい。

## `--list-subs`: 選べる字幕を調べる

`--list-subs` は、選べる字幕を言語ごとに一覧する。ただし YouTube では、自動翻訳の字幕が言語の組み合わせの数だけ並ぶ。Sintel で実行すると、出力は 4,700 行を超える。人が付けた字幕だけを見たいときは、`--print subtitles_table` を使う。

```console
$ yt-dlp --print subtitles_table 'https://www.youtube.com/watch?v=_cMxraX_5RE'
Language  Name                  Formats
bn        Bangla                vtt, srt, ttml, srv3, srv2, srv1, json3
en        English               vtt, srt, ttml, srv3, srv2, srv1, json3
de        German                vtt, srt, ttml, srv3, srv2, srv1, json3
hu        Hungarian             vtt, srt, ttml, srv3, srv2, srv1, json3
it        Italian               vtt, srt, ttml, srv3, srv2, srv1, json3
ml        Malayalam             vtt, srt, ttml, srv3, srv2, srv1, json3
pt-PT     Portuguese (Portugal) vtt, srt, ttml, srv3, srv2, srv1, json3
ru        Russian               vtt, srt, ttml, srv3, srv2, srv1, json3
es        Spanish               vtt, srt, ttml, srv3, srv2, srv1, json3
live_chat                       json
```

`Language` の列が言語コードで、`--sub-langs` に渡す値になる。`Formats` は選べるファイルの形式である。最後の `live_chat` は字幕ではなく、プレミア公開やライブ配信のときのチャットの記録で、yt-dlp はこれを字幕の一種として扱う。

## `--write-subs`: 字幕をファイルに書き出す

`--write-subs` で字幕を書き出し、`--sub-langs` で言語を選ぶ。

```console
$ yt-dlp --skip-download --write-subs --sub-langs ja,en 'https://www.youtube.com/watch?v=eRsGyueVLvQ'
...
[info] eRsGyueVLvQ: Downloading subtitles: ja, en
[info] eRsGyueVLvQ: Downloading 1 format(s): 400+251
[info] Writing video subtitles to: Sintel - Open Movie by Blender Foundation [eRsGyueVLvQ].ja.vtt
[download] Destination: Sintel - Open Movie by Blender Foundation [eRsGyueVLvQ].ja.vtt
[download] 100% of    1.57KiB in 00:00:00 at 9.17KiB/s
[info] Writing video subtitles to: Sintel - Open Movie by Blender Foundation [eRsGyueVLvQ].en.vtt
[download] Destination: Sintel - Open Movie by Blender Foundation [eRsGyueVLvQ].en.vtt
[download] 100% of    1.45KiB in 00:00:00 at 8.66KiB/s
$ ls
Sintel - Open Movie by Blender Foundation [eRsGyueVLvQ].en.vtt
Sintel - Open Movie by Blender Foundation [eRsGyueVLvQ].ja.vtt
```

字幕のファイル名は、動画のファイル名に言語コードを挟んだ形になる。多くのプレーヤーは動画と同じ名前の字幕ファイルを自動で読み込む。

`--sub-langs` には言語コードを `,` で区切って渡す。値は正規表現として扱われる。

| 書き方 | 選ばれる字幕 |
|---|---|
| `ja` | 日本語 |
| `ja,en` | 日本語と英語 |
| `en.*` | `en`、`en-US`、`en-GB` など、`en` で始まるもの |
| `all` | すべて |
| `all,-live_chat` | `live_chat` を除くすべて |

`--sub-langs` を付けないと、英語の字幕があればそれが、なければ最初に見つかった言語の字幕が一つだけ選ばれる。指定した言語の字幕がない動画では、`There are no subtitles for the requested languages` と表示されるだけで、エラーにはならない。

**`all` を指定すると `live_chat` も含まれる。** 長いライブ配信のチャットは数十 MB になり、取得にも時間がかかる。チャットが要らないなら、`all,-live_chat` と書く。

## `--write-auto-subs`: 自動生成の字幕を取る

YouTube の自動生成の字幕と自動翻訳の字幕は、`--write-subs` では取れない。`--write-auto-subs` を付ける。二つを両方付ければ、人が付けた字幕があるときはそれを、なければ自動生成の字幕を取る。

自動翻訳の字幕は YouTube の側の回数の制限にかかりやすい。本書の実行例を取っているあいだも、人が付けた字幕は取れるのに、自動翻訳の字幕だけが次のように拒まれた。

```console
$ yt-dlp --skip-download --write-auto-subs --sub-langs ja 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
...
[info] SkVqJ1SGeL0: Downloading subtitles: ja
[info] SkVqJ1SGeL0: Downloading 1 format(s): 399+251
[info] Writing video subtitles to: Caminandes 3： Llamigos [SkVqJ1SGeL0].ja.vtt
ERROR: Unable to download video subtitles for 'ja': HTTP Error 429: Too Many Requests
```

再生リストで自動生成の字幕を取るときは、`--sleep-subtitles` で字幕のダウンロードの前に待ち時間を入れる（[「`-r` / `--sleep-interval`: 速度と間隔を抑える」](../network/rate.md)）。

## `--convert-subs`: 字幕の形式を変える

YouTube の字幕は既定では WebVTT（`.vtt`）で書き出される。`--sub-format` で、サイトが用意している形式から選べる。`--sub-format srt/best` のように `/` で優先順を書く。

サイトが用意していない形式にしたいときは、`--convert-subs` で変換する。変換には ffmpeg を使う。

```console
$ yt-dlp --skip-download --write-subs --sub-langs ja --convert-subs srt 'https://www.youtube.com/watch?v=eRsGyueVLvQ'
...
[info] Writing video subtitles to: Sintel - Open Movie by Blender Foundation [eRsGyueVLvQ].ja.vtt
[download] Destination: Sintel - Open Movie by Blender Foundation [eRsGyueVLvQ].ja.vtt
[download] 100% of    1.57KiB in 00:00:00 at 14.23KiB/s
[SubtitlesConvertor] Converting subtitles
Deleting original file Sintel - Open Movie by Blender Foundation [eRsGyueVLvQ].ja.vtt (pass -k to keep)
$ head -8 *.ja.srt
1
00:01:47,250 --> 00:01:50,500
この剣には暗い過去が

2
00:01:51,800 --> 00:01:55,800
多くの罪なき人の血で汚れている

```

変換できる形式は `ass`、`lrc`、`srt`、`vtt` である。

## `--embed-subs`: 字幕を動画に埋め込む

`--embed-subs` は、字幕を動画ファイルの中に入れる。埋め込めるのは `mp4`、`webm`、`mkv` の動画である。

```console
$ yt-dlp -f 18 --embed-subs --sub-langs en,es 'https://www.youtube.com/watch?v=_cMxraX_5RE'
...
[info] _cMxraX_5RE: Downloading subtitles: en, es
[info] _cMxraX_5RE: Downloading 1 format(s): 18
[info] Writing video subtitles to: Sprite Fright - Blender Open Movie [_cMxraX_5RE].en.vtt
...
[info] Writing video subtitles to: Sprite Fright - Blender Open Movie [_cMxraX_5RE].es.vtt
...
[download] Sleeping 4.00 seconds as required by the site...
[download] Destination: Sprite Fright - Blender Open Movie [_cMxraX_5RE].mp4
[download] 100% of   23.82MiB in 00:00:01 at 21.57MiB/s
[EmbedSubtitle] Embedding subtitles in "Sprite Fright - Blender Open Movie [_cMxraX_5RE].mp4"
Deleting original file Sprite Fright - Blender Open Movie [_cMxraX_5RE].es.vtt (pass -k to keep)
Deleting original file Sprite Fright - Blender Open Movie [_cMxraX_5RE].en.vtt (pass -k to keep)
```

`Sleeping 4.00 seconds as required by the site` は、YouTube が形式の URL を使えるようになるまでの時間を指定していて、yt-dlp がそれを待っている、という表示である。字幕はいったんファイルに書き出され、埋め込んだあとに消される。`--embed-subs` と `--write-subs` を両方付けると、埋め込んだうえで字幕のファイルも残る。

埋め込んだ字幕はプレーヤーの字幕のメニューから言語を選んで表示する。映像に焼き付けられるわけではないので、消すことも切り替えることもできる。

## 字幕のダウンロードで出る警告

字幕のダウンロードで、次の警告が出ることがある。

```text
WARNING: The extractor specified to use impersonation for this download, but no impersonate target is available. If you encounter errors, then see  https://github.com/yt-dlp/yt-dlp#impersonation  for information on installing the required dependencies
```

YouTube の extractor は、字幕の取得をブラウザーに似せた通信で行おうとする。その通信に使う `curl_cffi` が入っていないと、この警告が出る。警告が出ても取得できることは多いが、失敗するようなら `curl_cffi` を入れる（[「通信の調整と不調の調べ方」](../network/README.md)）。
