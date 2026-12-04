# `-S`: reorder the criteria for "best"

A filter removes the formats that do not meet the condition, so it causes an error when no format does. If you write the wish "I want 480p, but something close is fine" with `-f`, you end up with a long selector that lists alternatives with `/`. `-S` (`--format-sort`) does not remove formats; it reassigns their ranking. Every video always has a first-ranked format, so there is no error.

```console
$ yt-dlp -S res:480 -O "%(format_id)s %(resolution)s %(ext)s" 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
397+251 854x480 webm
```

No `-f` is given, so the selector is still the default `bv*+ba/b`. What changed is the meaning of "best": the video that `bv*` selects went from 1080p to 480p.

## How to write a sort

Pass `-S` the fields to sort by, separated by `,`. Fields further left take priority. There are four forms.

| Form | Meaning |
|---|---|
| `res` | Larger is better |
| `+res` | Smaller is better |
| `res:480` | The largest at or below 480 is best. If nothing is at or below 480, the smallest |
| `filesize~50M` | The one closest to 50 MiB is best |

The main fields are as follows.

| Field | Meaning |
|---|---|
| `res` | The resolution. It is compared by the shorter of height and width, so it works correctly for portrait videos too |
| `height`, `width` | The height and width of the video |
| `fps` | The frame rate |
| `vcodec` | The video codec, in the order `av01` > `vp9.2` > `vp9` > `h265` > `h264` > `vp8` |
| `acodec` | The audio codec, in the order `flac` > `wav` > `opus` > `vorbis` > `aac` > `mp4a` > `mp3` |
| `codec` | The same as `vcodec,acodec` |
| `vext`, `aext` | The extensions of the video and the audio, in the orders `mp4` > `mov` > `webm` and `m4a` > `aac` > `mp3` |
| `ext` | The same as `vext,aext` |
| `size` | The file size. If there is no exact value, the approximate size is used |
| `br` | The bitrate |
| `proto` | The download method, in the order `https` > `http` > `m3u8` > DASH |
| `lang` | The language. Audio in the original language ranks above dubs and audio descriptions |
| `hdr` | The dynamic range |

## The default order

Without `-S`, the order is as follows.

```text
lang,quality,res,fps,hdr:12,vcodec,channels,acodec,size,br,asr,proto,ext,hasaud,source,id
```

If the resolutions are the same, yt-dlp compares the frame rate, and if those are the same, the codec, and so on down the list. What is distinctive is that it looks at resolution and codec before bitrate and size. In the first example, the AV1 format `399` was chosen from the three 1080p formats because `vcodec` ranks AV1 first, then VP9, then H.264.

Fields you pass with `-S` are added to the front of this list. `-S res:480` means that `res:480` has the highest priority, and the rest are compared in the default order.

## Commonly used specifications

Make the file as small as possible.

```console
$ yt-dlp -S +size,+br -O "%(format_id)s %(resolution)s %(ext)s" 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
160+139-drc 256x144 mp4
```

Prefer `mp4` and `m4a`. The resolution stays at the default, so a high one is selected.

```console
$ yt-dlp -S ext -O "%(format_id)s %(resolution)s %(ext)s" 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
399+140 1920x1080 mp4
```

Take up to 720p and, among formats of the same resolution, the one with the higher frame rate.

```console
$ yt-dlp -S res:720,fps 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
```

## A pitfall when preferring a codec

Suppose you want to prefer H.264 video so that the file plays on older devices. If you write `-S codec:h264`, the result is 360p.

```console
$ yt-dlp -S codec:h264 -O "%(format_id)s %(resolution)s %(ext)s" 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
18 640x360 mp4
```

**Fields you pass with `-S` take priority over the resolution.** `codec` is the same as `vcodec,acodec`, so the audio codec is also compared before the resolution. A video-only format has no audio codec, so it loses this comparison to the 360p `18`, which contains audio.

If you specify only the video codec, or put the audio codec after the resolution, the 1080p H.264 format is selected.

```console
$ yt-dlp -S vcodec:h264,res,acodec:aac -O "%(format_id)s %(resolution)s %(ext)s" 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
137+140 1920x1080 mp4
```

The `-t mp4` preset also puts the resolution after `vcodec:h264` and `acodec:aac` last ([`--alias` / `-t`: name a set of options](../config/alias.md)).

## Repeating `-S`

If you write `-S` more than once, the later ones are added in front of the earlier ones. `-S res:720 -S vcodec:h264` is the same as `-S vcodec:h264,res:720`. When a configuration file contains `-S`, the `-S` on the command line takes priority over the one in the file. To discard the configuration file's specification and go back to the default order, add `--format-sort-reset`.

## Check the order

The `-F` table lists formats from worst to best by the current criteria. If you run `-F` with `-S`, you can check the order that results from changing the criteria. The last row is the format that `b*` selects.

```console
$ yt-dlp -S +size -F 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
```
