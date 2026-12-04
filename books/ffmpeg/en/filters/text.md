# `drawtext` / `subtitles`: burn in text and subtitles

You want to put a title on a video. You want to show the time on a video you are using for checking. You want subtitles to be displayed no matter what the player's settings are. Drawing text into the picture is called burning in. Burned-in text becomes part of the picture, so you can neither remove it later nor switch it on and off.

To place a piece of text, use `drawtext`; to display a subtitle file at the right times, use `subtitles`.

## `drawtext`: draw text

```console
$ ffmpeg -v error -i input.mp4 -vf "drawtext=text=Sample:fontsize=64:fontcolor=white:x=40:y=40:box=1:boxcolor=black@0.5:boxborderw=10" -c:a copy text.mp4
```

| Option | Meaning |
|---|---|
| `text` | The text to draw |
| `fontsize` | The size of the text |
| `fontcolor` | The color of the text. You can add opacity with `@`, as in `white@0.8` |
| `x`, `y` | The position at which to place the text. The origin is the top left |
| `box` | If set to 1, a background is laid behind the text |
| `boxcolor` | The color of the background |
| `boxborderw` | The distance between the text and the edge of the background |

The position can be an expression. `w` and `h` are the width and height of the video, and `tw` and `th` are the width and height of the text to be drawn. To place the text in the center, write `x=(w-tw)/2:y=(h-th)/2`; to place it at the bottom right, write `x=w-tw-40:y=h-th-40`.

`drawtext` is available only when FFmpeg was built with libfreetype and libharfbuzz enabled. If `drawtext` is not in the list from `ffmpeg -filters`, your `ffmpeg` does not include it.

### Choose a font

Choose a font by writing its name in `font` or the path of a font file in `fontfile`. You can choose by name only in a build with libfontconfig enabled.

**When you draw Japanese, specify a font that has Japanese glyphs.** If the default font has no Japanese glyphs, the characters become square symbols.

```console
$ ffmpeg -v error -i input.mp4 -vf "drawtext=text=こんにちは:font=Noto Sans CJK JP:fontsize=64:fontcolor=white:x=40:y=40" -t 2 -an japanese.mp4
```

### Show the time

`%{...}` inside `text` is replaced with a value for each frame. `%{pts\:hms}` displays the time of that frame in the form `hours:minutes:seconds.milliseconds`.

```console
$ ffmpeg -v error -i input.mp4 -vf "drawtext=text='%{pts\:hms}':fontsize=48:fontcolor=white:x=w-tw-40:y=h-th-40:box=1:boxcolor=black@0.5" -c:a copy timecode.mp4
```

![Video with the time drawn at the bottom right](../images/drawtext-result.png)

The `:` between `pts` and `hms` is written `\:` so that it is not read as a separator between filter options. Write `%{n}` and you get the frame number.

When you want `:`, `'`, or `%` in the text, the layering of quotes and `\` gets complicated. In that case, the reliable way is to write the text in a file and have it read with `textfile`.

## `subtitles`: burn in a subtitle file

`subtitles` reads a subtitle file and draws it on the video in step with the timestamps. It is available when FFmpeg was built with libass enabled. The example `subs.srt` contains two subtitles, one from 1 to 4 seconds and one from 5 to 9 seconds.

```console
$ ffmpeg -v error -i input.mp4 -vf subtitles=subs.srt -c:a copy burned.mp4
```

Besides SRT, it can also read ASS and WebVTT. If you give it a video file, it uses the subtitle stream inside. To burn in the subtitles contained in `movie.mkv`, write the following.

```console
$ ffmpeg -v error -i movie.mkv -vf subtitles=movie.mkv -map 0:v -map 0:a:0 -c:a copy burned2.mp4
```

The same file name is written for both the input and `subtitles` because the filter reads the subtitles again itself. When there are several subtitle streams, choose one by number with `si`, as in `subtitles=movie.mkv:si=1`.

### Change the appearance

SRT is a format that carries only text and times, so the appearance comes from the defaults of `subtitles`. You can change it by passing ASS style fields to `force_style` in the form `name=value`, separated by `,`.

```console
$ ffmpeg -v error -i input.mp4 -vf "subtitles=subs.srt:force_style='FontName=Noto Sans CJK JP,FontSize=28,BorderStyle=3,OutlineColour=&H80000000'" -c:a copy styled.mp4
```

![Video with a subtitle burned in at the bottom on a translucent background](../images/subtitles-result.png)

| Field | Meaning |
|---|---|
| `FontName` | The name of the font |
| `FontSize` | The size of the text |
| `PrimaryColour` | The color of the text |
| `OutlineColour` | The color of the outline. When `BorderStyle=3`, the color of the background |
| `BorderStyle` | 1 is an outline; 3 lays a background |
| `MarginV` | The distance from the bottom edge |

Write colors in the form `&HAABBGGRR`. The first two digits are the transparency (00 is opaque), and the colors that follow are in the order blue, green, red. `&H80000000` is translucent black.

### When you combine it with cutting

**If you cut with `-ss` written on the input side, the subtitle timing is off.** An input `-ss` counts the video's timestamps again from 0, but the `subtitles` filter reads the subtitle file from the beginning. The result is that subtitles starting from 0 seconds are laid on a video cut from the 5-second mark.

```console
$ ffmpeg -v error -ss 5 -i input.mp4 -vf subtitles=subs.srt -t 3 -an shifted.mp4
```

In this example, the video from 5 to 8 seconds shows `こんにちは。`, which should appear from 1 to 4 seconds. When you cut while burning in subtitles, write `-ss` on the output side. An output `-ss` discards frames after they have passed through the filter, so the cut is made with the video and subtitle timing still in step.

```console
$ ffmpeg -v error -i input.mp4 -vf subtitles=subs.srt -ss 5 -t 3 -an synced.mp4
```

For how to include subtitles as a stream that can be switched on and off, without burning them in, see [`-c:s`: add and extract subtitles](../meta/subtitles.md).
