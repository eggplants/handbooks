# `ffprobe`: inspect the contents of a file

When a conversion does not go well, the cause is usually on the input side. The codec was not the one you expected, there were two audio streams, or the frame rate was not constant. Before thinking about `ffmpeg` options, first look at what the input contains. The command for that is `ffprobe`.

```console
$ ffprobe -hide_banner input.mp4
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
```

`-hide_banner` omits the display of the version and the build configuration. What remains is divided, from the top, into three parts: the container, information about the file as a whole, and the streams.

## The container and the file as a whole

`Input #0, mov,mp4,m4a,3gp,3g2,mj2` on the first line is the name of the demuxer that read this file. MP4 and QuickTime (MOV) have almost the same structure, so one demuxer reads both. That is why several names are joined by commas.

The `Duration` line shows the length, the start time, and the overall bitrate. The bitrate is the number of bits used for one second of data; `3255 kb/s` is about 400 kilobytes per second. Multiplying the length by the bitrate gives the size of the file.

## The stream lines

`Stream #0:0` and `Stream #0:1` are the streams inside the file. `#0:0` stands for "stream 0 of input 0", and both numbers start at 0. You also use these numbers when you select streams in `ffmpeg`.

Read the video line from left to right as follows.

| Display | Meaning |
|---|---|
| `h264 (High)` | Codec and profile |
| `yuv420p(progressive)` | Pixel format. It describes how color is stored and how many bits each pixel uses |
| `1280x720` | Resolution |
| `[SAR 1:1 DAR 16:9]` | The aspect ratio of a pixel, and the aspect ratio when the video is displayed |
| `3119 kb/s` | Bitrate of this stream |
| `30 fps` | Frame rate |
| `(default)` | A mark meaning that this is the stream a player selects by default |

The audio line lists the codec `aac (LC)`, the sample rate `48000 Hz`, the channel layout `stereo`, the sample format `fltp`, and the bitrate, in that order.

`30 tbr` and `15360 tbn` are values about the time base, that is, the step size of timestamps, and you can usually skip them.

## Extract a single value

This display is enough for a person to read, but it is not suited to use in a script. `ffprobe` can also select items and print them in a form that is easy for a machine to read. For example, to extract only the length, in seconds, write the following.

```console
$ ffprobe -v error -show_entries format=duration -of default=nw=1:nk=1 input.mp4
10.000000
```

`-show_entries` chooses the items to show, and `-of` chooses the output format. The details of the syntax, and how to produce JSON output, are explained in [`-show_entries` / `-of`: extract only the fields you need](../probe/entries.md).
