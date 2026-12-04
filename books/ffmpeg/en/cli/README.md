# Building a command line

Write `ffmpeg -i input.mp4 output.mkv -c copy` and you do not get a stream copy. Move `-c copy` before the output file name and it works as expected. What an `ffmpeg` option means is decided by where you write it as well as by what you write.

```console
$ ffmpeg -v warning -i input.mp4 output.mkv -c copy
Trailing option(s) found in the command: may be ignored.
```

A warning appears, but the conversion itself runs to the end with the default settings. It is not an error, so you will not notice it if you have added `-v error`.

## An option applies to the file that follows it

An `ffmpeg` command line has three parts, in this order from the start.

![Global options go first. Input options go before -i, and output options go before the output file name](../images/option-position.svg)

- Global options: options such as `-y` and `-v` that apply to the whole command. Write them first.
- Input options: written before `-i`. They apply only to the input specified by the `-i` that follows.
- Output options: written before the output file name. They apply only to the output that follows.

Every argument that does not come with `-i` is treated as an output file name. In the opening example, `-c copy` came after every output, so there was nothing for it to apply to.

Options reset every time a file is written. Writing two outputs shows this clearly.

```console
$ ffmpeg -v error -i input.mp4 -t 3 a.mp4 -c copy b.mkv
$ ffprobe -v error -show_entries format=duration -of csv=p=0 a.mp4
3.000000
$ ffprobe -v error -show_entries format=duration -of csv=p=0 b.mkv
10.026000
```

`-t 3` applied only to `a.mp4`, and `-c copy` applied only to `b.mkv`. `a.mp4` is a re-encoded 3-second video, and `b.mkv` is a copy of the whole 10 seconds. A single run reads the input only once, so when you make several outputs from the same input, this is faster than splitting the work into separate commands.

## The same option changes meaning with its position

Some options can be written for either an input or an output. These include time settings such as `-t` and `-ss`, and `-c`, `-r`, and `-f`. What they apply to changes with the position where you write them.

| Written as | Meaning |
|---|---|
| `-f lavfi -i testsrc2` | Specifies the format of the input |
| `-f matroska output.dat` | Specifies the format of the output |
| `-c:v h264 -i input.mp4` | Specifies the decoder that reads the input |
| `-c:v libx264 output.mp4` | Specifies the encoder that writes the output |
| `-t 3 -i input.mp4` | Limits the length read from the input to 3 seconds |
| `-t 3 output.mp4` | Stops writing when the output reaches 3 seconds |

For `-ss`, the position changes both the speed and the accuracy. This is explained in [`-ss` / `-t` / `-to`: cut out a range](../time/trim.md).

## Multiple inputs

You can write `-i` as many times as you like. The inputs are numbered 0, 1, 2, and so on in the order you write them, and a stream is referred to as "input number:stream number". `0:1` is the second stream of the first input.

The remaining pages of this chapter use `movie.mkv`, which has four streams, as their example. You make it by adding an 880 Hz audio stream and subtitles to the video and audio of `input.mp4`. The subtitles are the following `subs.srt`.

```console
$ cat subs.srt
1
00:00:01,000 --> 00:00:04,000
こんにちは。

2
00:00:05,000 --> 00:00:09,000
これは字幕の例です。
```

```console
$ ffmpeg -v error -i input.mp4 -f lavfi -i sine=frequency=880:sample_rate=48000 -i subs.srt -map 0:v -map 0:a -map 1:a -map 2 -c:v copy -c:a aac -ac 2 -t 10 -metadata:s:a:0 language=jpn -metadata:s:a:1 language=eng -metadata:s:s:0 language=jpn movie.mkv
$ ffprobe -v error -show_entries stream=index,codec_type,codec_name:stream_tags=language -of csv=p=0 movie.mkv
0,h264,video
1,aac,audio,jpn
2,aac,audio,eng
3,ass,subtitle,jpn
```

There are three inputs, four uses of `-map`, and a row of options with `:v` or `:s:a:0` attached. It is long, but all of it is output options, applying to `movie.mkv`. How to read `:v` and `:a:0` is explained in [Stream specifiers: reading the `:v` in `-c:v`](specifiers.md), and `-map` is explained in [`-map`: choose the streams for the output](map.md).

The resulting `movie.mkv` contains the video, Japanese audio, English audio, and subtitles. The subtitle codec is `ass` because the default subtitle encoder for Matroska is ASS.
