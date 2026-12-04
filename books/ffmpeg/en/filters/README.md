# Filters

You want to halve the size of a video. You want to put a logo in a corner. You want it at double speed. All of these modify the decoded frames, and in `ffmpeg` filters handle them. There are several hundred filters, but the rules for writing them are common to all. Once you learn the rules, you can write even a filter you have never used by looking at `ffmpeg -h filter=name`.

## Writing a single filter

Write a filter as its name followed by `=` and the options. Options take the form `name=value` and are separated by `:`.

```text
scale=w=640:h=360
```

The commonly used options can be written by position alone, without their names. For `scale`, the first is the width and the second is the height, so `scale=640:360` means the same thing.

## There are two ways to connect filters

![-vf passes a single stream through filters in order. -filter_complex takes several inputs by label and can combine them into one](../images/filtergraph.svg)

To apply filters one after another to a single video stream, use `-vf`. Join the filters with `,` and the video passes through them from left to right. For audio, use `-af`.

```console
$ ffmpeg -v error -i input.mp4 -vf "scale=640:-2,fps=15" -af "volume=0.5" small.mp4
$ ffprobe -v error -select_streams v:0 -show_entries stream=width,height,r_frame_rate -of default=nw=1 small.mp4
width=640
height=360
r_frame_rate=15/1
```

Processing with branches, such as taking two videos and making one, or splitting one into two, cannot be written with `-vf`. Use `-filter_complex` and connect filters by attaching labels of the form `[name]` to their inputs and outputs. This is explained in [`-filter_complex`: connect multiple inputs and outputs](complex.md).

The whole set of connected filters is called a filtergraph.

## Put the filtergraph in quotes

Filtergraphs often contain characters that the shell treats specially, such as `,`, `;`, `[`, and `(`. If you enclose the whole thing in quotes, it reaches `ffmpeg` without being interpreted by the shell. The examples in this book enclose filtergraphs in `"`, except for simple ones.

When you want a `,` or `:` inside the value of a filter option, put a `\` before it or enclose the value in `'`, to distinguish it from the separators on `ffmpeg`'s side. A `,` inside an expression is a common example.

```console
$ ffmpeg -v error -i input.mp4 -vf "hflip=enable='between(t,2,5)'" -c:a copy flip.mp4
```

`hflip` is a filter that flips left and right, and if you give `enable` an expression, the filter works only while the expression is true. `between(t,2,5)` is true while the time `t` is between 2 and 5 seconds. The expression is enclosed in `'` so that the `,` inside it is not read as a filter separator. `enable` is an option that many filters share, and you can tell whether it is available from the last line of `ffmpeg -h filter=name`.

## Filters and stream copy cannot be combined

Filters work on decoded frames, so a stream that has a filter applied is always re-encoded. Write one together with `-c copy` and the command stops with an error.

```console
$ ffmpeg -v error -i input.mp4 -vf "scale=640:-2" -c copy bad.mp4
[vost#0:0/copy @ 0x638d173bfdc0] Filtergraph 'scale=640:-2' was specified, but codec copy was selected. Filtering and streamcopy cannot be used together.
Error opening output file bad.mp4.
Error opening output files: Invalid argument
```

If you filter the video, write only `-c:a copy`; if you filter the audio, write only `-c:v copy`. The side you do not filter can simply be copied.
