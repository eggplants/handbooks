# `-F` / `-f`: list and choose formats

If you specify nothing, yt-dlp selects the best format. You do not always want that, though. 720p is enough for watching on a phone, and sometimes you want to limit data use. A video site offers a single video in dozens of formats that differ in resolution and codec. `-f` decides which of them to download, and `-F` shows you the choices.

## `-F`: list formats

With `-F` (`--list-formats`), yt-dlp shows the available formats as a table without downloading anything.

```console
$ yt-dlp -F 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
...
[info] Available formats for SkVqJ1SGeL0:
ID      EXT   RESOLUTION FPS CH |   FILESIZE   TBR PROTO | VCODEC          VBR ACODEC      ABR ASR MORE INFO
------------------------------------------------------------------------------------------------------------------------------
sb3     mhtml 48x27        1    |                  mhtml | images                                  storyboard
...
233     mp4   audio only        |                  m3u8  | audio only          unknown             [en] Default, low
...
140     m4a   audio only      2 |    2.32MiB  130k https | audio only          mp4a.40.2  130k 44k [en] medium, m4a_dash
251     webm  audio only      2 |    2.36MiB  132k https | audio only          opus       132k 48k [en] medium, webm_dash
...
18      mp4   640x360     24  2 | ≈  6.42MiB  359k https | avc1.42001E         mp4a.40.2       44k [en] 360p
...
232     mp4   1280x720    24    | ~ 27.97MiB 1564k m3u8  | avc1.4D401F   1564k video only
136     mp4   1280x720    24    |   11.05MiB  618k https | avc1.4D401F    618k video only          720p, mp4_dash
247     webm  1280x720    24    |   16.05MiB  898k https | vp9            898k video only          720p, webm_dash
398     mp4   1280x720    24    |   12.80MiB  716k https | av01.0.05M.08  716k video only          720p, mp4_dash
...
137     mp4   1920x1080   24    |   35.84MiB 2004k https | avc1.640028   2004k video only          1080p, mp4_dash
248     webm  1920x1080   24    |   26.44MiB 1478k https | vp9           1478k video only          1080p, webm_dash
399     mp4   1920x1080   24    |   22.86MiB 1278k https | av01.0.08M.08 1278k video only          1080p, mp4_dash
```

This video has 48 formats, and only some are shown here. Each line is one format, and formats lower in the list are judged to be of better quality. The main columns mean the following.

| Column | Meaning |
|---|---|
| `ID` | The format ID. You use it when you specify a format with `-f` |
| `EXT` | The extension, which shows the kind of container |
| `RESOLUTION` | The resolution. Formats with only audio show `audio only` |
| `FILESIZE` | The file size. `≈` is an approximate value that the site reports, and `~` is a value yt-dlp calculated from the bitrate and the length |
| `TBR` | The average bitrate of video and audio combined (kbps) |
| `PROTO` | The download method. `https` is a single file, and `m3u8` is HLS, which downloads small fragments in order |
| `VCODEC` | The video codec. `avc1` is H.264, `vp9` and `vp09` are VP9, and `av01` is AV1 |
| `ACODEC` | The audio codec. `mp4a` is AAC |

The table contains three kinds of formats.

![A video-only format and an audio-only format are downloaded separately and merged into one file](../images/merge.svg)

- Audio-only formats. These are the lines where `RESOLUTION` is `audio only`, and `VCODEC` is `audio only` too.
- Video-only formats. These are the lines where `ACODEC` is `video only`. The high resolutions exist only in this kind.
- Formats with video and audio together. In this video, `18` (360p) is the only one.

If you want a 1080p video, the only way is to download one video-only format and one audio-only format and merge them. That is why `399+251` was selected in the first example. `sb0` to `sb3` are the preview images shown on the seek bar (storyboards), not videos.

## `-f`: specify a format by ID

Pass an ID to `-f` (`--format`) to download that format.

```console
$ yt-dlp -f 18 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
...
[info] SkVqJ1SGeL0: Downloading 1 format(s): 18
[download] Destination: Caminandes 3： Llamigos [SkVqJ1SGeL0].mp4
[download] 100% of    6.41MiB in 00:00:00 at 9.80MiB/s
```

`18` has video and audio together, so there is no merge step.

Joining two IDs with `+` downloads both and merges them. The next example combines a 720p H.264 video (`136`) and AAC audio (`140`).

```console
$ yt-dlp -f 136+140 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
...
[info] SkVqJ1SGeL0: Downloading 1 format(s): 136+140
[download] Destination: Caminandes 3： Llamigos [SkVqJ1SGeL0].f136.mp4
[download] 100% of   11.05MiB in 00:00:00 at 23.53MiB/s
[download] Destination: Caminandes 3： Llamigos [SkVqJ1SGeL0].f140.m4a
[download] 100% of    2.32MiB in 00:00:00 at 42.05MiB/s
[Merger] Merging formats into "Caminandes 3： Llamigos [SkVqJ1SGeL0].mp4"
Deleting original file Caminandes 3： Llamigos [SkVqJ1SGeL0].f136.mp4 (pass -k to keep)
Deleting original file Caminandes 3： Llamigos [SkVqJ1SGeL0].f140.m4a (pass -k to keep)
```

The combination of H.264 and AAC is merged into `mp4`, which is easy to play even on older devices and software.

## Choose without IDs

IDs differ from video to video and from site to site. Another video may not have `136`, so writing IDs directly is a poor fit for playlists and configuration files. yt-dlp has two ways to choose by conditions instead of IDs.

One is `-S`, which changes the criteria for "best". The next command selects the best format at 720p or lower.

```console
$ yt-dlp -S res:720 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
```

The other is to write conditions in `-f`, as in `-f 'bv*[height<=720]+ba'`. Both are explained in the [Format selection](../format/README.md) chapter. For everyday use, remembering a short specification such as `-S res:720` is enough.
