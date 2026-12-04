# `overlay`: lay one video over another

You want to put a logo or a watermark in a corner of a video. You want to lay a small camera picture over a corner of a screen recording. `overlay` is a filter that lays another video or image on top of one video. It has two inputs, so you write it with `-filter_complex`.

First, make a logo to use in the examples. It is a 200×80 PNG with white text on a blue rectangle.

```console
$ ffmpeg -v error -f lavfi -i "color=c=0x3f7bdc:size=200x80,drawtext=text=acme:fontcolor=white:fontsize=48:x=(w-tw)/2:y=(h-th)/2" -frames:v 1 logo.png
```

Lay it over the top right of `input.mp4`.

```console
$ ffmpeg -v error -i input.mp4 -i logo.png -filter_complex "[0:v][1:v]overlay=W-w-20:20" -c:a copy logo.mp4
```

![Video with the logo overlaid at the top right](../images/overlay-result.png)

`[0:v][1:v]overlay` puts the one written first, `[0:v]`, underneath and the one written second, `[1:v]`, on top. The options of `overlay` are the x and y of the position at which to place the upper video.

## Write the position as an expression

For the position you can write an expression that uses the following variables.

| Variable | Meaning |
|---|---|
| `W`, `H` | Width and height of the lower video |
| `w`, `h` | Width and height of the upper video |
| `t` | Time (seconds) |

`W-w-20:20` is the position 20 pixels from the right edge and 20 pixels from the top edge. The four corners and the center can be written as follows.

| Position | Expression |
|---|---|
| Top left | `20:20` |
| Top right | `W-w-20:20` |
| Bottom left | `20:H-h-20` |
| Bottom right | `W-w-20:H-h-20` |
| Center | `(W-w)/2:(H-h)/2` |

## Resize before overlaying

If the logo is too large, shrink it with `scale` before overlaying. Attach a label to the shrunk result and pass it to `overlay`.

```console
$ ffmpeg -v error -i input.mp4 -i logo.png -filter_complex "[1:v]scale=100:-1[small];[0:v][small]overlay=20:H-h-20" -c:a copy logo-small.mp4
```

In the same way, you can overlay a small video on top of another video. The following example shrinks the video of `movie.mkv` to a width of 320 and overlays it at the bottom right.

```console
$ ffmpeg -v error -i input.mp4 -i movie.mkv -filter_complex "[1:v]scale=320:-2[pip];[0:v][pip]overlay=W-w-20:H-h-20" -map 0:a -c:a copy pip.mp4
```

Use `-map` to decide which input's audio to use. Here, `-map 0:a` selected the audio of `input.mp4`. No label was attached to the output of the filter, so the video goes into the output automatically.

## Transparent areas

The transparent parts of a PNG let the video underneath show through as they are. To make the whole logo translucent, change its transparency before overlaying. `colorchannelmixer=aa=0.5` halves the opacity. `format=rgba` is inserted to convert to a format that can carry transparency.

```console
$ ffmpeg -v error -i input.mp4 -i logo.png -filter_complex "[1:v]format=rgba,colorchannelmixer=aa=0.5[logo];[0:v][logo]overlay=W-w-20:20" -c:a copy logo-alpha.mp4
```

## Overlay for a limited time

If you give `enable` an expression, the overlay is applied only while the expression is true. The following example shows the logo only from 2 to 5 seconds.

```console
$ ffmpeg -v error -i input.mp4 -i logo.png -filter_complex "[0:v][1:v]overlay=W-w-20:20:enable='between(t,2,5)'" -c:a copy logo-timed.mp4
```

## Output length

By default, the output of `overlay` continues to match the longer of the lower and upper videos. A still image ends after a single frame, so when you overlay an image on a video, the output ends at the length of the video. When you overlay videos on each other and want to cut off at the shorter one, specify `overlay=shortest=1`.

Conversely, when you put a still image underneath and overlay a video on it, the image has to be read repeatedly. Write the input option `-loop 1` before the image. The image then continues endlessly, so decide the length with `shortest=1` or `-t`.

```console
$ ffmpeg -v error -f lavfi -i "color=c=white:size=1280x720" -frames:v 1 bg.png
$ ffmpeg -v error -loop 1 -i bg.png -i input.mp4 -filter_complex "[1:v]scale=960:-2[v];[0:v][v]overlay=(W-w)/2:(H-h)/2:shortest=1" -map 1:a -c:a copy framed.mp4
$ ffprobe -v error -show_entries format=duration -of csv=p=0 framed.mp4
10.000000
```
