# What `ffmpeg` is

FFmpeg is a software package that bundles libraries and command-line tools for converting and processing video and audio. It is developed by the FFmpeg project, and the source code is published at <https://git.ffmpeg.org/ffmpeg.git>. Development takes place at <https://code.ffmpeg.org/FFmpeg/FFmpeg> and on the mailing list. Most of it is written in C, with assembly where speed matters.

A note on naming first. This book writes FFmpeg when it means the project or the software as a whole, and `ffmpeg` when it means the command.

## The three commands and the libraries

FFmpeg includes three commands.

| Command | Role |
|---|---|
| `ffmpeg` | Reads files or streams, converts them, and writes the result |
| `ffprobe` | Examines the contents of a file and displays them |
| `ffplay` | Opens a window and plays |

All three are built on the same libraries: libavcodec, which implements the codecs; libavformat, which implements containers and protocols; libavfilter, which implements filters; and others. A file that `ffmpeg` can read can also be inspected with `ffprobe` and played with `ffplay`.

## The conversion pipeline

Whatever conversion `ffmpeg` performs, it chains the same five kinds of components in order.

![A demuxer splits the input into streams, a decoder decodes them, a filter processes them, an encoder compresses them, and a muxer assembles the output](../images/pipeline.svg)

1. The demuxer reads the input container and splits it into packets, one sequence per stream. A packet is a piece of data that is still compressed.
2. The decoder decodes packets into frames. A frame is a single image for video and a fixed number of samples for audio.
3. The filter processes the frames. Resizing, overlaying text, and changing the volume happen here.
4. The encoder compresses frames and turns them back into packets.
5. The muxer writes the packets into the output container.

Almost every option in this book is a setting for one of these five. `-c:v libx264` selects an encoder, `-vf scale=640:-2` adds a filter, and `-f mp4` selects a muxer. If you keep in mind which component an option applies to, even a long command becomes easier to read.

## License

FFmpeg is licensed under the LGPL, version 2.1 or later. However, if you build it with certain filters enabled, or with external GPL libraries such as libx264 and libx265 enabled, the build as a whole becomes GPL. Many of the executables that are distributed include libx264, so they are GPL.

You can display the license of your `ffmpeg` with `-L`. For the `ffmpeg` used for the examples in this book, it looks like this.

```console
$ ffmpeg -hide_banner -L
ffmpeg is free software; you can redistribute it and/or modify
it under the terms of the GNU General Public License as published by
the Free Software Foundation; either version 3 of the License, or
(at your option) any later version.

ffmpeg is distributed in the hope that it will be useful,
but WITHOUT ANY WARRANTY; without even the implied warranty of
MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
GNU General Public License for more details.

You should have received a copy of the GNU General Public License
along with ffmpeg.  If not, see <http://www.gnu.org/licenses/>.
```

If you only use it yourself, you do not need to worry about this difference. When you embed `ffmpeg` in a product and distribute it, you need to check the build configuration and the license.
