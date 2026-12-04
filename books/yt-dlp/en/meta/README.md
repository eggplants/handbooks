# Subtitles and metadata

A video page holds more than the video itself: subtitles, thumbnails, the description, chapters, the uploader, and the upload date. If you want to find saved videos later or watch them comfortably in a player, you want to keep this information along with them.

There are two ways to keep it.

![Accompanying information is either written as separate files next to the video or embedded in the video file](../images/sidecar-embed.svg)

One is to write it as separate files next to the video. The option names start with `--write-`.

```console
$ yt-dlp --skip-download --write-thumbnail --write-description --write-info-json 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
...
[info] SkVqJ1SGeL0: Downloading 1 format(s): 399+251
[info] Writing video description to: Caminandes 3： Llamigos [SkVqJ1SGeL0].description
[info] Downloading video thumbnail 41 ...
[info] Writing video thumbnail 41 to: Caminandes 3： Llamigos [SkVqJ1SGeL0].webp
[info] Writing video metadata as JSON to: Caminandes 3： Llamigos [SkVqJ1SGeL0].info.json
$ ls
Caminandes 3： Llamigos [SkVqJ1SGeL0].description
Caminandes 3： Llamigos [SkVqJ1SGeL0].info.json
Caminandes 3： Llamigos [SkVqJ1SGeL0].webp
```

`--skip-download` is given, so the video is not downloaded and only the accompanying files are written. Each file has the same name as the video, with only the extension different.

The other is to embed it in the video file. The option names start with `--embed-`. You end up with a single file, and the information does not get separated when you move or copy it. In exchange, whether something can be embedded depends on the kind of container, and embedding requires ffmpeg.

| Information | Write | Embed |
|---|---|---|
| Subtitles | `--write-subs` | `--embed-subs` |
| Thumbnail | `--write-thumbnail` | `--embed-thumbnail` |
| Tags such as the title and uploader | | `--embed-metadata` |
| Chapters | | `--embed-chapters` |
| Description | `--write-description` | Included in `--embed-metadata` |
| All information (JSON) | `--write-info-json` | `--embed-info-json` |

Either way, the source is the information obtained by extraction. You can also rewrite that information before using it.
