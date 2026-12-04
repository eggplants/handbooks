# `--merge-output-format` / `--remux-video` / `--recode-video`: choose the container

The file made in the first example was `webm`. Many readers probably wanted `mp4`. The extension of a video file shows the kind of container it is. A container is separate from the video and audio data (the codecs) inside it, and each container can hold only certain codecs. yt-dlp chose `webm` because the selected combination of video and audio fits in `webm`.

## How the extension is decided when merging

When merging video and audio, yt-dlp looks at the two codecs and decides the container in this order.

1. `mp4`, if both video and audio use codecs that fit in `mp4` (H.264, H.265, AV1, AAC, and so on)
2. `webm`, if both use codecs that fit in `webm` (VP8, VP9, AV1, Opus, Vorbis)
3. The extension of the two original files, if they are of the same family (`mp4` and `m4a`, or `webm` and `webm`)
4. `mkv`, if none of the above applies

The default selection `399+251` is a combination of AV1 and Opus, which falls under 2. A combination that fits neither `mp4` nor `webm`, such as H.264 video with Opus audio, becomes `mkv`. `mkv` can hold almost any codec.

There are therefore two ways to change the extension: choose formats whose codecs fit the container you want, or specify the container itself.

## Get `mp4` by choosing formats

If you choose codecs that fit in `mp4`, the merged result is `mp4`. The `-S ext` shown in [`-S`: reorder the criteria for "best"](sort.md) prefers `mp4` video and `m4a` audio.

```console
$ yt-dlp -S ext -O "%(format_id)s %(resolution)s %(ext)s" 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
399+140 1920x1080 mp4
```

The video is still AV1, so on a device that cannot play AV1, the file will not play even though its extension is `mp4`. If you want a file that plays anywhere, make the codecs H.264 and AAC too. The `-t mp4` preset is that specification.

```console
$ yt-dlp -t mp4 -O "%(format_id)s %(resolution)s %(ext)s" 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
137+140 1920x1080 mp4
```

H.264 compresses less efficiently than AV1, so the file gets larger at the same resolution. For this video, the video stream grows from 22.86 MiB to 35.84 MiB.

## `--merge-output-format`: specify the container for merging

`--merge-output-format` specifies the containers that yt-dlp may use when merging.

```console
$ yt-dlp -S res:720 --merge-output-format mkv -O "%(format_id)s %(resolution)s %(ext)s" 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
398+251 1280x720 mkv
```

You can specify `avi`, `flv`, `mkv`, `mov`, `mp4`, or `webm`, and you can list them in order of preference, separated by `/`, as in `mp4/mkv`. `mp4/mkv` produces `mp4` if the combination fits in `mp4`, and `mkv` if it does not.

**This option works only when there is a merge.** When you download a format that already has video and audio together, the original extension stays. It also does not change how formats are chosen. If you add only `--merge-output-format mp4`, AV1 and Opus are still selected, and you get an `mp4` with Opus in it.

## `--remux-video`: remux the finished file

`--remux-video` puts the file into a different container after the download and merge are finished. It also works when there was no merge.

```console
$ yt-dlp -f 18 --remux-video mkv 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
...
[info] SkVqJ1SGeL0: Downloading 1 format(s): 18
[download] Destination: Caminandes 3： Llamigos [SkVqJ1SGeL0].mp4
[download] 100% of    6.41MiB in 00:00:00 at 17.22MiB/s
[VideoRemuxer] Remuxing video from mp4 to mkv; Destination: Caminandes 3： Llamigos [SkVqJ1SGeL0].mkv
Deleting original file Caminandes 3： Llamigos [SkVqJ1SGeL0].mp4 (pass -k to keep)
```

Remuxing only moves the data into a new container; the video and audio data are not re-created. It is therefore fast, and the picture quality does not change. It fails, however, if the target container does not accept the codec.

You can write rules for each original extension, as in `aac>m4a/mov>mp4/mkv`. Read this as: remux `aac` into `m4a`, `mov` into `mp4`, and everything else into `mkv`.

## `--recode-video`: re-encode the video and audio

`--recode-video` re-encodes the video and audio with ffmpeg so that the result is in the format you specify.

```console
$ yt-dlp -f 18 --recode-video webm 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
```

In the output, a line `[VideoConvertor] Converting video from mp4 to webm` appears instead of `[VideoRemuxer]`.

It can produce the target format from any combination, but it takes time in proportion to the length of the video, and the quality drops a little. If the site offers a format with the codec you want, choosing that format is better than re-encoding. `--recode-video` is the last resort for when none of the available formats is what you want.

The differences between the three options are summarized here.

| Option | When it works | Re-encodes the data |
|---|---|---|
| `--merge-output-format` | When video and audio are merged | No |
| `--remux-video` | After the download, when the extension differs | No |
| `--recode-video` | After the download, when the extension differs | Yes |

To change the arguments passed to ffmpeg in detail, use `--postprocessor-args` (`--ppa`). Pass the name of the post-processor and the arguments, separated by `:`, as in `--ppa "Merger:-movflags +faststart"`.
