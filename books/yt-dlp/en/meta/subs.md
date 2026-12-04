# `--write-subs` / `--embed-subs`: get subtitles

Subtitles are not downloaded unless you ask for them. To get them, decide whether to write them out or embed them, and choose the languages. On YouTube, subtitles added by people and automatically generated subtitles are handled separately, and this is where people tend to stumble.

## `--list-subs`: check which subtitles are available

`--list-subs` lists the available subtitles by language. On YouTube, however, automatic translations are listed for every language combination. Run on Sintel, the output exceeds 4,700 lines. To see only the subtitles that people added, use `--print subtitles_table`.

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

The `Language` column holds the language code, which is the value you pass to `--sub-langs`. `Formats` lists the file formats you can choose. The last entry, `live_chat`, is not subtitles but a record of the chat during a premiere or live stream, which yt-dlp treats as a kind of subtitles.

## `--write-subs`: write subtitles to files

Write subtitles with `--write-subs` and choose the languages with `--sub-langs`.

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

A subtitle file's name is the video's file name with the language code inserted. Many players load a subtitle file with the same name as the video automatically.

Pass `--sub-langs` language codes separated by `,`. The values are treated as regular expressions.

| Form | Subtitles selected |
|---|---|
| `ja` | Japanese |
| `ja,en` | Japanese and English |
| `en.*` | Those that start with `en`, such as `en`, `en-US`, and `en-GB` |
| `all` | All |
| `all,-live_chat` | All except `live_chat` |

Without `--sub-langs`, the English subtitles are selected if there are any; otherwise only one set of subtitles, in the first language found, is selected. For a video that has no subtitles in the specified languages, yt-dlp only prints `There are no subtitles for the requested languages`, and this is not an error.

**Specifying `all` includes `live_chat` too.** The chat of a long live stream can run to tens of megabytes and takes time to download. If you do not need the chat, write `all,-live_chat`.

## `--write-auto-subs`: get automatically generated subtitles

YouTube's automatically generated subtitles and automatic translations cannot be downloaded with `--write-subs`. Add `--write-auto-subs`. If you give both options, yt-dlp takes the subtitles that people added when there are any, and the automatically generated ones when there are not.

Automatic translations easily run into YouTube's rate limits. While the examples in this book were being run, subtitles added by people could be downloaded, but only the automatic translations were refused, as follows.

```console
$ yt-dlp --skip-download --write-auto-subs --sub-langs ja 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
...
[info] SkVqJ1SGeL0: Downloading subtitles: ja
[info] SkVqJ1SGeL0: Downloading 1 format(s): 399+251
[info] Writing video subtitles to: Caminandes 3： Llamigos [SkVqJ1SGeL0].ja.vtt
ERROR: Unable to download video subtitles for 'ja': HTTP Error 429: Too Many Requests
```

When you download automatically generated subtitles for a playlist, add a wait before each subtitle download with `--sleep-subtitles` ([`-r` / `--sleep-interval`: limit speed and intervals](../network/rate.md)).

## `--convert-subs`: change the subtitle format

By default, YouTube subtitles are written as WebVTT (`.vtt`). With `--sub-format`, you can choose from the formats the site offers. Write the order of preference with `/`, as in `--sub-format srt/best`.

When you want a format the site does not offer, convert with `--convert-subs`. Conversion uses ffmpeg.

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

The Japanese lines are the subtitle text itself: "This sword has a dark past" and "It is stained with the blood of many innocent people". The formats you can convert to are `ass`, `lrc`, `srt`, and `vtt`.

## `--embed-subs`: embed subtitles in the video

`--embed-subs` puts subtitles inside the video file. You can embed them in `mp4`, `webm`, and `mkv` videos.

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

`Sleeping 4.00 seconds as required by the site` means that YouTube specified how long to wait before the format's URL becomes usable, and yt-dlp is waiting for that time. The subtitles are first written to files and deleted after they are embedded. If you give both `--embed-subs` and `--write-subs`, the subtitle files are kept as well as embedded.

To show embedded subtitles, choose a language from the player's subtitle menu. They are not burned into the picture, so you can turn them off or switch between them.

## Warnings during subtitle downloads

A subtitle download can produce the following warning.

```text
WARNING: The extractor specified to use impersonation for this download, but no impersonate target is available. If you encounter errors, then see  https://github.com/yt-dlp/yt-dlp#impersonation  for information on installing the required dependencies
```

The YouTube extractor tries to download subtitles with traffic that imitates a browser. If `curl_cffi`, which that traffic needs, is not installed, this warning appears. The download often succeeds despite the warning, but if it fails, install `curl_cffi` ([Tuning the connection and troubleshooting](../network/README.md)).
