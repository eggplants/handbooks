# Hardware encoders

Encode many long videos and the CPU stays busy for hours. On a machine with a GPU or dedicated circuitry, you can hand the encoding over to it and finish several times faster. In exchange, the picture quality at the same bitrate often falls short of libx264 and libx265. Hardware encoders suit recording and streaming where you want speed, and do not suit archiving where you want to squeeze the size down.

A hardware encoder does not work unless both the device and the driver are in place. The environment used for this book has no supported device, so the commands on this page were not run. They show only the syntax.

## Find out what is available

An encoder name takes the form of a codec name with the hardware method attached.

| Method | Target | Example encoders |
|---|---|---|
| NVENC | NVIDIA GPUs | `h264_nvenc`, `hevc_nvenc`, `av1_nvenc` |
| QSV | Intel GPUs | `h264_qsv`, `hevc_qsv`, `av1_qsv` |
| AMF | AMD GPUs (Windows) | `h264_amf`, `hevc_amf` |
| VAAPI | Intel and AMD GPUs on Linux | `h264_vaapi`, `hevc_vaapi` |
| VideoToolbox | macOS | `h264_videotoolbox`, `hevc_videotoolbox` |

To find out whether your `ffmpeg` includes them, use `-encoders`.

```console
$ ffmpeg -hide_banner -encoders | grep -E "nvenc|qsv|amf|vaapi|videotoolbox"
```

Even if they appear in the list, they are not guaranteed to work on that machine. The list shows only what was enabled at build time. Check by actually encoding a short video.

`-hwaccels` displays the methods available for hardware decoding. In the environment used for this book, it looks like this.

```console
$ ffmpeg -hide_banner -hwaccels
Hardware acceleration methods:
drm
```

## Encode

Pass the name of the encoder to `-c:v`.

```console
$ ffmpeg -i input.mp4 -c:v h264_nvenc -preset p5 -cq 23 -c:a copy output.mp4
$ ffmpeg -i input.mp4 -c:v h264_videotoolbox -b:v 4M -c:a copy output.mp4
```

How you specify quality differs from encoder to encoder, and libx264's `-crf` cannot be used. For `h264_nvenc`, `-cq` plays a similar role; for `h264_qsv`, `-global_quality`; and for `h264_vaapi`, `-qp`. `h264_videotoolbox` takes either a bitrate with `-b:v` or a quality with `-q:v`. To find out which options are available, use a command such as `ffmpeg -h encoder=h264_nvenc`.

## Leave decoding to the hardware too

If you write `-hwaccel` as an input option, decoding is also done in hardware.

```console
$ ffmpeg -hwaccel cuda -hwaccel_output_format cuda -i input.mp4 -c:v h264_nvenc -c:a copy output.mp4
```

`-hwaccel_output_format cuda` keeps the decoded frames in GPU memory. It saves the trouble of copying frames to main memory, but ordinary filters such as `scale` can no longer be used. Use a dedicated filter that runs on the GPU (`scale_cuda` for NVIDIA).

With VAAPI, you specify the device to use and insert a filter that sends frames to the GPU.

```console
$ ffmpeg -vaapi_device /dev/dri/renderD128 -i input.mp4 -vf 'format=nv12,hwupload' -c:v h264_vaapi -qp 23 -c:a copy output.mp4
```

If it does not work, first remove `-hwaccel` and try with only the encoding handed to the hardware. This lets you tell whether the cause is on the decoding side or the encoding side.
