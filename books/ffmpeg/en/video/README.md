# Encoding video

The same 10-second video can come out at 300 kilobytes or at 8 megabytes, depending on the settings. Most of a video's size is taken up by the video stream, and how you encode it governs the file size, the picture quality, and the time the conversion takes.

There are three things to decide.

- Codec: which of H.264, H.265, AV1, and VP9 to compress with
- Quality: how much information you can afford to discard
- Speed: how much time you can spend on encoding

The codec is often decided by whether the playback side supports it. When in doubt, choose H.264, because almost every device and browser can play it. H.265 and AV1 can deliver the same picture quality at a smaller size, but they take longer to encode, and some environments cannot play them.

| Codec | Encoder | Suited to |
|---|---|---|
| H.264 | `libx264` | Anything that must play everywhere |
| H.265 (HEVC) | `libx265` | Archiving, and viewing only on supporting devices |
| AV1 | `libsvtav1` | Web delivery, where size is the priority |
| VP9 | `libvpx-vp9` | Distribution in WebM |

Quality and speed are set with encoder options. For libx264, they are `-crf` and `-preset`.

![-crf trades picture quality against file size, and -preset trades encoding time against file size](../images/crf-preset.svg)

`-crf` sets the quality. A smaller value raises the picture quality and makes the file larger. `-preset` sets how much effort the encoder spends on compression. The more effort it spends, the smaller the file for the same quality. It helps to think in this order: set the quality with `-crf`, then choose `-preset` to match the time you can wait.

When you want to fix the file size first, specify a bitrate instead of a quality. With either method, whether the resulting file plays on the recipient's device is a separate matter, decided by the pixel format and the container settings.
