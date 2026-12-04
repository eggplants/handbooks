# `libsvtav1` / `libvpx-vp9`: encode AV1 and VP9

You want to shave every byte you can off a video for the web. AV1 and VP9, which are newer than H.264, can represent the same appearance with fewer bits. Both were created as royalty-free codecs, and the major browsers can play them.

To make the comparison easy, encode a video shrunk to 640×360 with H.264, AV1, and VP9. `-vf scale=640:-2` is a filter that shrinks the width to 640 pixels.

```console
$ ffmpeg -v error -i input.mp4 -vf scale=640:-2 -c:v libx264 -an h264.mp4
$ ffmpeg -v error -i input.mp4 -vf scale=640:-2 -c:v libsvtav1 -crf 35 -preset 8 -an av1.mp4 2>/dev/null
$ ffmpeg -v error -i input.mp4 -vf scale=640:-2 -c:v libvpx-vp9 -crf 32 -an vp9.webm
$ ls -sh h264.mp4 av1.mp4 vp9.webm
308K av1.mp4
488K h264.mp4
608K vp9.webm
```

The scale of the CRF value differs from codec to codec, so these differences in size are not simply differences in compression efficiency. Just remember that, although the option is called `-crf` for every encoder, you cannot carry a value over from one encoder to another.

## `libsvtav1`: encode AV1

There are several AV1 encoders. libsvtav1 (SVT-AV1) balances speed and compression well and suits everyday use.

| Option | Range | Meaning |
|---|---|---|
| `-crf` | 0 to 63 | Quality. The smaller, the higher the quality. Try starting around 30 |
| `-preset` | 0 to 13 | Speed. The larger, the faster and the weaker the compression |

Unlike libx264, `-preset` is specified as a number. The direction can also look reversed, so be careful. In libx264, `veryslow` gave the highest compression, but in libsvtav1 the smaller numbers give higher compression and are slower.

**Even with `-v error`, libsvtav1 prints its own log.** SVT-AV1 writes its list of settings directly to standard error, so `ffmpeg`'s `-v` cannot suppress it. In the example above, standard error was discarded altogether with `2>/dev/null`. This method also discards `ffmpeg`'s errors, so if something goes wrong, remove it and run again.

AV1 can go into MP4, Matroska, or WebM.

## `libvpx-vp9`: encode VP9

VP9 is often used together with WebM. It is also the default video codec when you make the output `.webm` in `ffmpeg`.

libvpx-vp9 also takes its quality from `-crf`. The range is 0 to 63, and it is a good idea to start around 31.

**If you write both `-crf` and `-b:v`, the meaning of `-crf` changes.** With `-crf` alone, quality is held constant. If you also write a nonzero value for `-b:v`, the bitrate is held to that value and `-crf` acts as an upper limit on quality. For video with a lot of motion, the specified quality is not reached. Many older explanations write `-crf 32 -b:v 0`. `-b:v 0` is the same as the default value, so the result is the same whether you write it or not.

libvpx-vp9 is slow. In the environment used for this book, encoding a 10-second 1280×720 video with the default settings took more than a minute. `-cpu-used` is an option that sets the balance between speed and compression with a value from 0 to 8; the larger the value, the faster. The default is 1. Adding `-row-mt 1` makes it easier to use multiple threads.

```console
$ ffmpeg -v error -stats -i input.mp4 -vf scale=640:-2 -c:v libvpx-vp9 -crf 32 -cpu-used 4 -row-mt 1 -an vp9-fast.webm
frame=  300 fps= 75 q=32.0 Lsize=     657KiB time=00:00:10.00 bitrate= 538.2kbits/s speed=2.49x elapsed=0:00:04.02
```

## Pairing with audio codecs

The only audio that WebM can hold is Vorbis and Opus. If you output to `.webm`, the default is Opus, so you do not need to specify it. When you put AV1 in MP4, use AAC or Opus for the audio.
