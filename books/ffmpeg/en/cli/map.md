# `-map`: choose the streams for the output

You convert a video with two audio streams to MP4, and one of them is gone. The subtitles are not there either. `ffmpeg` did not break anything: because you gave no instruction, `ffmpeg` chose for itself which streams to put in the output.

```console
$ ffmpeg -v error -i movie.mkv auto.mp4
$ ffprobe -v error -show_entries stream=index,codec_type,codec_name:stream_tags=language -of csv=p=0 auto.mp4
0,h264,video,und
1,aac,audio,jpn
```

Four streams became two.

## How streams are chosen when you specify nothing

Without `-map`, `ffmpeg` selects one stream of each type, by the following rules.

- Video: the one with the highest resolution
- Audio: the one with the most channels
- Subtitles: the first one found, but only when the output container has a default subtitle encoder and the subtitle type (text or image) matches it

In a tie, the one with the lower number is selected. The two audio streams in `movie.mkv` are both stereo, so the Japanese one, which comes first, was selected. MP4 has no default subtitle encoder, so the subtitles were not selected.

These rules work well for a video with one video stream and one audio stream. In any other case, choose the streams yourself with `-map`.

## The `-map` syntax

Give `-map` either an "input number" or an "input number:stream specifier". Once you write even one `-map`, the automatic selection no longer takes place, and only what you wrote goes into the output.

![Of the four input streams, only the video and the second audio stream named with -map go into the output](../images/map.svg)

To take out only the video and the English audio, write the following.

```console
$ ffmpeg -v error -i movie.mkv -map 0:v -map 0:a:1 -c copy eng.mp4
$ ffprobe -v error -show_entries stream=index,codec_type,codec_name:stream_tags=language -of csv=p=0 eng.mp4
0,h264,video,und
1,aac,audio,eng
```

The output streams are arranged in the order of the `-map` options. Write `-map 0:a:1 -map 0:v` and the audio becomes stream 0 and the video stream 1.

To include all streams, write `-map 0` with no specifier.

```console
$ ffmpeg -v error -i movie.mkv -map 0 -c copy all.mkv
$ ffprobe -v error -show_entries stream=index,codec_type,codec_name:stream_tags=language -of csv=p=0 all.mkv
0,h264,video
1,aac,audio,jpn
2,aac,audio,eng
3,ass,subtitle,jpn
```

When you change the container with stream copy, it helps to remember `-map 0 -c copy` as a pair. With `-c copy` alone, audio or subtitle streams can be lost.

## When some stream cannot go into the output

`-map 0` fails if there is a stream that the output container cannot hold. The subtitles in `movie.mkv` are ASS, which cannot go into MP4.

```console
$ ffmpeg -v error -i movie.mkv -map 0 -c copy all.mp4
[mp4 @ 0x585d5fd06600] Could not find tag for codec ass in stream #3, codec not currently supported in container
[out#0/mp4 @ 0x585d5fd26b40] Could not write header (incorrect codec parameters ?): Invalid argument
```

There are two ways to deal with it. One is to exclude the streams that cannot be held. Put a `-` at the start of a `-map` argument and it becomes an instruction to remove streams from those selected so far.

```console
$ ffmpeg -v error -i movie.mkv -map 0 -map -0:s -c copy nosub.mp4
$ ffprobe -v error -show_entries stream=index,codec_type,codec_name:stream_tags=language -of csv=p=0 nosub.mp4
0,h264,video,und
1,aac,audio,jpn
2,aac,audio,eng
```

The other is to convert just that stream to a codec that suits the container. The text subtitles that MP4 can hold are `mov_text`, so re-encode only the subtitles.

```console
$ ffmpeg -v error -i movie.mkv -map 0 -c copy -c:s mov_text all.mp4
$ ffprobe -v error -show_entries stream=index,codec_type,codec_name:stream_tags=language -of csv=p=0 all.mp4
0,h264,video,und
1,aac,audio,jpn
2,aac,audio,eng
3,mov_text,subtitle,jpn
```

## `?`: do not fail when a stream is absent

If a stream you specify with `-map` is not in the input, `ffmpeg` stops with an error.

```console
$ ffmpeg -v error -i input.mp4 -map 0:v -map 0:s -c copy out.mkv
Stream map '' matches no streams.
To ignore this, add a trailing '?' to the map.
Failed to set value '0:s' for option 'map': Invalid argument
Error parsing options for output file out.mkv.
Error opening output files: Invalid argument
```

When you process several files with the same command, some have subtitles and some do not. Add `?` at the end of the specification and it is not an error even if no stream matches.

```console
$ ffmpeg -v error -i input.mp4 -map 0:v -map 0:a? -map 0:s? -c copy out.mkv
$ ffprobe -v error -show_entries stream=index,codec_type,codec_name -of csv=p=0 out.mkv
0,h264,video
1,aac,audio
```

## Collect streams from separate inputs

When there are several inputs, write `-map` with different input numbers. The following example combines the video of `input.mp4` with audio prepared separately.

```console
$ ffmpeg -v error -f lavfi -i sine=frequency=220:duration=10 narration.wav
$ ffmpeg -v error -i input.mp4 -i narration.wav -map 0:v -map 1:a -c:v copy -c:a aac replaced.mp4
$ ffprobe -v error -show_entries stream=index,codec_type,codec_name -of csv=p=0 replaced.mp4
0,h264,video
1,aac,audio
```

`-map 0:v` selects the video of the first input, and `-map 1:a` selects the audio of the second input. The audio that `input.mp4` had originally was not selected, so it is not in the output.

## `-vn` / `-an` / `-sn`: exclude streams by type

If all you need is to exclude every stream of one type, there is a shorter way than `-map`. `-vn` keeps video out of the output, `-an` keeps audio out, and `-sn` keeps subtitles out.

```console
$ ffmpeg -v error -i movie.mkv -an -sn -c copy video-only.mp4
$ ffprobe -v error -show_entries stream=index,codec_type,codec_name -of csv=p=0 video-only.mp4
0,h264,video
```

These apply on top of both the automatic selection and `-map`. Write `-map 0 -an` and the output contains all streams except the audio.
