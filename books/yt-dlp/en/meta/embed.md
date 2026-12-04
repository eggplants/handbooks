# `--embed-thumbnail` / `--embed-metadata`: embed thumbnails and tags

When you add a downloaded video to a media player's library, the title column may show the raw file name and the icon may be solid black. This happens because the player looks at the tags and cover image inside the file. yt-dlp can write the information obtained by extraction as tags and embed the thumbnail as the cover image.

## Embed everything at once

This embeds all three of subtitles, thumbnail, and tags at once.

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

What remains is a single video file. Check its contents with ffprobe.

```console
$ ffprobe -v error -show_entries stream=index,codec_type,codec_name:stream_tags=language:stream_disposition=attached_pic -of compact *.mp4
stream|index=0|codec_name=h264|codec_type=video|disposition:attached_pic=0|tag:language=eng
stream|index=1|codec_name=aac|codec_type=audio|disposition:attached_pic=0|tag:language=eng
stream|index=2|codec_name=mov_text|codec_type=subtitle|disposition:attached_pic=0|tag:language=eng
stream|index=3|codec_name=mov_text|codec_type=subtitle|disposition:attached_pic=0|tag:language=spa
stream|index=4|codec_name=bin_data|codec_type=data|disposition:attached_pic=0|tag:language=eng
stream|index=5|codec_name=png|codec_type=video|disposition:attached_pic=1
```

Besides the video and audio, it contains English and Spanish subtitles (2 and 3), chapter information (4), and a cover image (5).

## `--embed-metadata`: write tags

`--embed-metadata` writes information about the video into the file's tags.

```console
$ ffprobe -v error -show_entries format_tags=title,artist,date,comment -of default=nw=1 *.mp4
TAG:title=Sprite Fright - Blender Open Movie
TAG:artist=Blender Studio
TAG:date=20211029
TAG:comment=https://www.youtube.com/watch?v=_cMxraX_5RE
```

Which field becomes which tag is fixed. The main ones are as follows.

| Tag | Source field |
|---|---|
| `title` | `track`, or `title` if there is none |
| `date` | `upload_date` |
| `description`, `synopsis` | `description` |
| `purl`, `comment` | `webpage_url` |
| `artist` | The first of `artist`, `creator`, `uploader`, and `uploader_id` that has a value |
| `genre` | The first of `genre`, `categories`, and `tags` that has a value |
| `album` | `album`, or `series` if there is none |
| `track` | `track_number` |

The video's URL goes into `comment`, so you can trace where a file came from later. The kinds of tags you can write depend on the container, and tags it cannot accept are discarded.

**`--embed-metadata` embeds chapters too.** If the video has chapters, the chapter breaks appear on the player's seek bar. To embed only chapters, use `--embed-chapters`; to add tags without chapters, write `--embed-metadata --no-embed-chapters`.

For `mkv` files, `--embed-info-json` can embed the whole info.json as an attachment.

To change the values that are written, read [`--parse-metadata` / `--replace-in-metadata`: rewrite metadata](parse.md).

## `--embed-thumbnail`: use the thumbnail as the cover image

`--embed-thumbnail` downloads the thumbnail and embeds it as the cover image. In the output above, the `webp` thumbnail is converted to `png` before it is embedded. This is because the image formats that `mp4` can hold are limited, and the conversion happens automatically.

The tool used for embedding depends on the container. mutagen is used for `mp4` and `m4a`, and ffmpeg for `mkv` and `mp3`. The official executables include mutagen.

You can embed thumbnails in audio files too. Combined with `-x`, the thumbnail appears as the album art in a music player ([Turn a playlist into tagged audio files](../recipes/music.md)).

## `--write-thumbnail`: write the thumbnail to a file

`--write-thumbnail` writes the thumbnail as an image file. A site provides several thumbnails of different sizes for one video, and yt-dlp picks the largest. `--list-thumbnails` lists the thumbnails you can choose from.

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

What gets written is `41`, the last one. To write all of them, add `--write-all-thumbnails`.

YouTube thumbnails are often `webp`. If you want `jpg` or `png`, convert with `--convert-thumbnails jpg`.
