# Syntax for time, size, and color

The values you pass to `ffmpeg` options and filters share common notations. This page collects the ones that appeared in this book, by kind.

## Time

A time passed to `-ss`, `-t`, `-to`, and the like can be written in two ways.

| Form | Example | Meaning |
|---|---|---|
| `[hours:]minutes:seconds[.fraction]` | `1:30`, `01:02:03.5` | 1 minute 30 seconds, 1 hour 2 minutes 3.5 seconds |
| `seconds[.fraction][unit]` | `90`, `2.5`, `1500ms`, `200000us` | 90 seconds, 2.5 seconds, 1500 milliseconds, 200000 microseconds |

A leading `-` makes the value negative. It is used as in `-sseof -10` and `-itsoffset -0.5`.

## Numeric suffixes

Numbers that express bitrates and sizes can take a suffix.

| Suffix | Multiplier | Example |
|---|---|---|
| `k`, `K` | 1000 | `-b:a 128k` |
| `M` | 1000000 | `-b:v 2M` |
| `G` | 1000000000 | `-fs 1G` |
| `Ki`, `Mi`, `Gi` | 1024, 1024², 1024³ | `-fs 700Mi` |

`-fs` is an option that stops writing when the size of the output exceeds the value.

## Video size

Write a size as `widthxheight`. Commonly used sizes have names.

| Name | Size |
|---|---|
| `qvga` | 320×240 |
| `vga` | 640×480 |
| `hd480` | 852×480 |
| `hd720` | 1280×720 |
| `hd1080` | 1920×1080 |
| `uhd2160` | 3840×2160 |
| `4k` | 4096×2160 |

`4k` refers to 4096×2160, the standard used in cinema. What television and streaming call 4K is 3840×2160, and you write that as `uhd2160`.

```console
$ ffprobe -v error -f lavfi -i color=s=hd720 -show_entries stream=width,height -of csv=p=0:s=x
1280x720
```

With the `scale` filter, it is common to write the width and height separately, separated by `:`, as in `scale=1280:720`. You can also write it by name, as `scale=hd720`.

## Frame rate

Write a frame rate as a number or a fraction. The 29.97 frames per second that comes from television broadcasting is, to be exact, `30000/1001`.

| Written as | Meaning |
|---|---|
| `30` | 30 frames per second |
| `30000/1001` | 29.97 frames per second |
| `24000/1001` | 23.976 frames per second |
| `1/5` | 1 frame every 5 seconds |

`ffprobe` also displays frame rates as fractions such as `30/1`.

## Color

Write a color as a name or in hexadecimal.

| Form | Example |
|---|---|
| Name | `red`, `white`, `black`, `gray` |
| `0xRRGGBB` | `0x3f7bdc` |
| `#RRGGBB` | `#3f7bdc` |
| `color@opacity` | `black@0.5`, `0x3f7bdc@0.8` |

Opacity is a value from 0 to 1, where 0 is transparent and 1 is opaque. In the shell, `#` begins a comment, so enclose the value in quotes when you use the `#RRGGBB` form. You can list the names you can use with `ffmpeg -colors`.

## Filter expressions

Many filter options accept an expression in place of a number. Besides the four arithmetic operations and parentheses, the following functions are available.

| Function | Value |
|---|---|
| `min(a,b)`, `max(a,b)` | The smaller, the larger |
| `between(x,a,b)` | 1 if x is at least a and at most b, otherwise 0 |
| `gt(a,b)`, `gte(a,b)`, `lt(a,b)`, `lte(a,b)` | The result of a comparison. 1 if true, 0 if false |
| `eq(a,b)` | 1 if a and b are equal |
| `if(c,a,b)` | a if c is not 0, b if c is 0 |
| `mod(a,b)` | The remainder of a divided by b |
| `trunc(x)`, `round(x)`, `floor(x)`, `ceil(x)` | Truncate, round to the nearest integer, round down, round up |

The variables you can use are fixed for each filter. Here are the ones that appeared in this book.

| Filter | Variables |
|---|---|
| `scale` | `iw`, `ih` (the width and height of the input) |
| `crop` | `iw`, `ih` |
| `pad` | `iw`, `ih`, `ow`, `oh` (the width and height after adding margins) |
| `overlay` | `W`, `H` (the lower video), `w`, `h` (the upper video), `t` (the time) |
| `drawtext` | `w`, `h` (the video), `tw`, `th` (the text), `t` |
| `setpts` | `PTS` (the original timestamp) |
| `enable` | `t` (the time), `n` (the frame number) |

Expressions often contain a `,`. So that it is not read as a filter separator, enclose the expression in `'` or write the `,` as `\,`.

## Stream specifiers

Written after an option name with a `:`, a specifier selects the streams the option applies to. This is explained in detail in [Stream specifiers: reading the `:v` in `-c:v`](../cli/specifiers.md).

| Specifier | Selected streams |
|---|---|
| None | All streams |
| `v`, `a`, `s` | All video, audio, or subtitle streams |
| `v:0`, `a:1` | The first video stream, the second audio stream |
| `2` | The third stream overall |
| `m:language:eng` | Streams whose `language` metadata is `eng` |

With `-map`, put the input number before the specifier, as in `0:a:1`.
