# `-hide_banner` / `-loglevel` / `-stats`: read the log and progress output

Run `ffmpeg` and dozens of lines of text fill the screen. Until you are used to it, it is hard even to tell from this output whether the conversion succeeded or failed. The order of the display, however, is the same every time. If you know the order, you can quickly find the lines worth looking at.

Here is an example run with stream copy, so that no encoder statistics are printed.

```console
$ ffmpeg -hide_banner -i input.mp4 -c copy output.mkv
Input #0, mov,mp4,m4a,3gp,3g2,mj2, from 'input.mp4':
  Metadata:
    major_brand     : isom
    minor_version   : 512
    compatible_brands: isomiso2avc1mp41
    encoder         : Lavf63.16.100
  Duration: 00:00:10.00, start: 0.000000, bitrate: 3255 kb/s
  Stream #0:0[0x1](und): Video: h264 (High) (avc1 / 0x31637661), yuv420p(progressive), 1280x720 [SAR 1:1 DAR 16:9], 3119 kb/s, 30 fps, 30 tbr, 15360 tbn (default)
    Metadata:
      handler_name    : VideoHandler
      encoder         : Lavc63.24.100 libx264
  Stream #0:1[0x2](und): Audio: aac (LC) (mp4a / 0x6134706D), 48000 Hz, stereo, fltp, 125 kb/s (default)
    Metadata:
      handler_name    : SoundHandler
Stream mapping:
  Stream #0:0 -> #0:0 (copy)
  Stream #0:1 -> #0:1 (copy)
Output #0, matroska, to 'output.mkv':
  Metadata:
    encoder         : Lavf63.16.100
  Stream #0:0(und): Video: h264 (High) (avc1 / 0x31637661), yuv420p(progressive), 1280x720 [SAR 1:1 DAR 16:9], q=2-31, 3119 kb/s, 30 fps, 30 tbr, 1k tbn (default)
    Metadata:
      handler_name    : VideoHandler
      encoder         : Lavc63.24.100 libx264
  Stream #0:1(und): Audio: aac (LC) ([255][0][0][0] / 0x00FF), 48000 Hz, stereo, fltp, 125 kb/s (default)
    Metadata:
      handler_name    : SoundHandler
Press [q] to stop, [?] for help
[out#0/matroska @ 0x62d06ec40240] video:3808KiB audio:154KiB subtitle:0KiB other streams:0KiB global headers:0KiB muxing overhead: 0.156025%
frame=  300 fps=0.0 q=-1.0 Lsize=    3968KiB time=00:00:10.00 bitrate=3249.0kbits/s speed=2.01e+03x elapsed=0:00:00.00
```

Without `-hide_banner`, the version and the build configuration are printed before this. That display is called the banner. After the banner come the following four parts, in order.

1. `Input #0`: the contents of the input. It is the same as the `ffprobe` display.
2. `Stream mapping`: which input stream becomes which output stream.
3. `Output #0`: the contents of the output.
4. The progress line that begins with `frame=`.

## `Stream mapping`: what becomes what

This is the part to look at first when something does not work.

```text
Stream mapping:
  Stream #0:0 -> #0:0 (copy)
  Stream #0:1 -> #0:1 (copy)
```

The left of the arrow is the input and the right is the output, with the processing written in parentheses. For stream copy it is `(copy)`; for re-encoding, the decoder and encoder names are listed, as in `(h264 (native) -> h264 (libx264))`. Here you can check whether an unintended stream was selected, and whether something you meant to copy is being re-encoded.

## The progress line

The `frame=` line is overwritten in place as processing proceeds.

| Field | Meaning |
|---|---|
| `frame` | Number of video frames written |
| `fps` | Number of frames processed per second |
| `q` | The quantizer value the encoder is using. `-1.0` for stream copy |
| `size` | The size written so far. On the last line it becomes `Lsize` |
| `time` | Duration written |
| `bitrate` | Average bitrate so far |
| `speed` | How many times faster than playback speed the processing runs |
| `elapsed` | Elapsed time |

In a long conversion, you can estimate the remaining time from `time` and `speed`. For a 2-hour video with `time=00:30:00` and `speed=2x`, the remaining hour and a half is processed at double speed, so about 45 minutes are left.

If you return to the prompt after the progress line without any error, the conversion succeeded. The exit code is also 0.

## `-loglevel`: change how much is displayed

`-loglevel` decides up to which severity messages are displayed. It can be shortened to `-v`.

| Value | What is displayed |
|---|---|
| `quiet` | Nothing |
| `fatal` | Only errors that prevent continuing |
| `error` | Errors |
| `warning` | Errors and warnings |
| `info` | The default. The display seen so far |
| `verbose` | More detail than `info` |
| `debug` | Output for debugging |

The `-v error` that the examples in this book use is the setting that shows only errors. The banner is also part of the `info` display, so with `-v error` you do not need `-hide_banner`.

```console
$ ffmpeg -v error -i input.mp4 -c copy -y output.mkv
```

Nothing is displayed. **`-v error` hides warnings too.** Warnings include notices of timestamp anomalies and of options that were ignored. When the result is not what you expected, remove `-v error` or change it to `-v warning`, and run again.

## `-stats` / `-progress`: show only the progress

`-v error` also suppresses the progress line. To watch how far a long conversion has got, add `-stats`.

```console
$ ffmpeg -v error -stats -i input.mp4 -y output.mkv
frame=  300 fps=126 q=-1.0 Lsize=    3682KiB time=00:00:10.00 bitrate=3016.7kbits/s speed= 4.2x elapsed=0:00:02.37
```

To have another program read the progress, use `-progress`. It writes lines of the form `name=value`, in groups, to the destination you specify. `-` means standard output.

```console
$ ffmpeg -v error -nostats -progress - -i input.mp4 -c copy -y output.mkv
frame=300
fps=0.00
stream_0_0_q=-1.0
bitrate=3249.0kbits/s
total_size=4063384
out_time_us=10005333
out_time_ms=10005333
out_time=00:00:10.005333
dup_frames=0
drop_frames=0
speed=1.27e+03x
progress=end
```

During a conversion, this group is written repeatedly. The last line of a group is `progress=continue` while the work is under way and `progress=end` when it is finished.

## `-report`: keep the log in a file

When you report a bug, or want to investigate a cause later, use `-report` to save the log in a file.

```console
$ ffmpeg -v error -report -i input.mp4 -c copy -y output.mkv
$ ls
ffmpeg-20261203-143324.log
input.mp4
output.mkv
```

A file named `ffmpeg-date-time.log` is created in the current directory. Even when you narrow the on-screen output with `-v error`, the file is written at the `debug` level, so it runs to several hundred lines even for a short conversion.

## `-nostdin`: stop reading keyboard input

`Press [q] to stop, [?] for help` in the log shows that key presses are accepted while it runs. Press `q` and it closes the output written so far properly and exits.

This mechanism causes trouble inside a shell script loop. If you call `ffmpeg` while reading file names one line at a time with `while read`, `ffmpeg` reads the following characters from standard input, and the beginning of the next file name is lost. When you call it from a script, add `-nostdin` so that it does not read standard input. A concrete example is in [Convert all the videos in a directory](../recipes/batch.md).
