# `-ss` / `-t` / `-to`: cut out a range

You want only the 3 seconds starting at the 4-second mark of a video. Specify the start position with `-ss` and the length with `-t`.

```console
$ ffmpeg -v error -ss 4 -i input.mp4 -t 3 cut.mp4
$ ffprobe -v error -show_entries format=duration -of csv=p=0 cut.mp4
3.000000
```

`-ss 4` was written before `-i`, as an input option. `ffmpeg` skips ahead in the input to the 4-second mark and then starts decoding. `-t 3` is an output option, and it stops writing when the output reaches 3 seconds.

## How to write times

Write a time or a length as a number of seconds or in the form `hours:minutes:seconds`.

| Written as | Meaning |
|---|---|
| `90` | 90 seconds |
| `1:30` | 1 minute 30 seconds |
| `01:02:03.5` | 1 hour 2 minutes 3.5 seconds |
| `1500ms` | 1500 milliseconds |

```console
$ ffmpeg -v error -ss 0:04 -i input.mp4 -t 1500ms short.mp4
$ ffprobe -v error -show_entries format=duration -of csv=p=0 short.mp4
1.500000
```

## The difference between `-t` and `-to`

`-t` specifies a length, and `-to` specifies an end time. If you write both, `-t` takes precedence.

`-to` needs care when you combine it with `-ss`. When you skip ahead with an input `-ss`, the output timestamps are counted again from 0. A `-to` written as an output option is judged by these recounted times.

```console
$ ffmpeg -v error -ss 4 -i input.mp4 -to 7 wrong.mp4
$ ffprobe -v error -show_entries format=duration -of csv=p=0 wrong.mp4
6.000000
```

**You meant to cut out the 3 seconds from the 4-second mark to the 7-second mark, but you got a 6-second video.** `-to 7` was interpreted as "until the output reaches 7 seconds", and since the input ends at 10 seconds, the 6 seconds from the 4-second mark to the end were written.

To specify the end by the time in the original video, also write `-to` as an input option, before `-i`.

```console
$ ffmpeg -v error -ss 4 -to 7 -i input.mp4 right.mp4
$ ffprobe -v error -show_entries format=duration -of csv=p=0 right.mp4
3.000000
```

If in doubt, use `-t`, which specifies a length, and this mismatch does not occur.

## Where to write `-ss`

`-ss` can also be written as an output option.

```console
$ ffmpeg -v error -i input.mp4 -ss 4 -t 3 cut2.mp4
$ ffprobe -v error -show_entries format=duration -of csv=p=0 cut2.mp4
3.000000
```

The result is the same 3-second video, but the processing in between differs. An `-ss` written as an input option jumps to that position in the file. An `-ss` written as an output option decodes the input from the start and discards the frames until it reaches that position. With a 10-second video you cannot see the difference, but if you cut out a part near the end of a 2-hour video, you would be decoding and discarding 2 hours' worth of video from the start.

When you re-encode, the output starts exactly at the specified position wherever you write it. So unless you have a reason not to, write it as an input option, before `-i`. You need to write it on the output side when a filter uses the time counted from the start of the input. The `subtitles` filter, which burns in subtitles, is an example, and it is covered in [`drawtext` / `subtitles`: burn in text and subtitles](../filters/text.md).

## `-sseof`: count from the end

To get only the last 2 seconds, pass a negative value to `-sseof`. Taking the end of the file as 0, it starts reading from the position that many seconds back.

```console
$ ffmpeg -v error -sseof -2 -i input.mp4 tail.mp4
$ ffprobe -v error -show_entries format=duration -of csv=p=0 tail.mp4
2.000000
```

## Cut without re-encoding

All the examples so far re-encode the video and audio. Add `-c copy` and you can cut without re-encoding.

```console
$ ffmpeg -v error -ss 4 -i input.mp4 -t 3 -c copy fast.mkv
$ ffprobe -v error -show_entries format=duration -of csv=p=0 fast.mkv
7.066000
```

**You specified 3 seconds, but you got a 7-second video.** With stream copy, the video cannot start from an arbitrary position. The reason and what to do about it are explained in [Keyframes and `-c copy`: why cuts land in the wrong place](keyframes.md).
