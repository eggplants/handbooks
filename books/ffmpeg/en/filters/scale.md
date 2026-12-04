# `scale` / `crop` / `pad`: change the size

You want to shrink a video shot in 4K to full HD before handing it over. You want to make a landscape video fill a portrait screen. There are three filters that change size, and each has a different role. `scale` enlarges and shrinks, `crop` cuts out, and `pad` adds margins.

## `scale`: enlarge or shrink

Give `scale` a width and a height.

```console
$ ffmpeg -v error -i input.mp4 -vf scale=640:360 -c:a copy small.mp4
$ ffprobe -v error -select_streams v:0 -show_entries stream=width,height -of csv=p=0 small.mp4
640,360
```

If you write both width and height, you have to work out the original aspect ratio yourself. If you set one of them to `-1`, a value that preserves the aspect ratio is calculated from the other. However, `-1` fails when the calculation leaves a fraction.

```console
$ ffmpeg -v error -i input.mp4 -vf scale=853:-1 -c:a copy odd.mp4 2>&1 | head -2
[libx264 @ 0x5b6c2aca1d80] width not divisible by 2 (853x480)
[vost#0:0/libx264 @ 0x5b6c2acd3dc0] [enc:libx264 @ 0x5b6c2acc7180] Error while opening encoder - maybe incorrect parameters such as bit_rate, rate, width or height.
```

When libx264 encodes in `yuv420p`, the width and height must be even, because color is recorded for every 2×2 block of pixels. Write `-2` and the value is rounded to an even number while preserving the aspect ratio. If you make the width odd, you have to fix that one yourself.

```console
$ ffmpeg -v error -i input.mp4 -vf scale=854:-2 -c:a copy even.mp4
$ ffprobe -v error -select_streams v:0 -show_entries stream=width,height -of csv=p=0 even.mp4
854,480
```

If you fix one dimension and leave the other to be calculated, you can always use `-2`.

Values can also be written as expressions. `iw` and `ih` are the width and height of the input.

```console
$ ffmpeg -v error -i input.mp4 -vf "scale=iw/2:ih/2" -c:a copy half.mp4
$ ffprobe -v error -select_streams v:0 -show_entries stream=width,height -of csv=p=0 half.mp4
640,360
```

The output option `-s 640x360` works the same as adding `scale` at the end of the filters. When you combine it with other filters, use `scale`, where you can decide the order yourself.

## When the aspect ratio changes

Suppose you want to turn a 1280×720 landscape video into a 720×720 square. Write `scale=720:720` and the pixel dimensions become 720×720, but the picture is squashed horizontally. In this case `ffmpeg` writes information into the file for displaying at the original aspect ratio, so some players stretch the picture back out to landscape. Either way, you do not get a picture that fits the square frame with its shape preserved.

![To make a landscape video square, scale alone distorts the shape. crop cuts off the edges, and pad adds margins](../images/scale-crop-pad.svg)

There are two ways to change the aspect ratio while preserving the shape: cut off the edges, or add margins.

## `crop`: cut out a region

Give `crop` the width and height to cut out and the position of the top left corner. If you omit the position, the center is cut out.

```console
$ ffmpeg -v error -i input.mp4 -vf "crop=720:720" -c:a copy cropped.mp4
$ ffprobe -v error -select_streams v:0 -show_entries stream=width,height -of csv=p=0 cropped.mp4
720,720
```

To cut out from the top left, write `crop=720:720:0:0`; for the right edge, write `crop=720:720:iw-720:0`.

`crop` is also used to remove black bars from the top and bottom, or the left and right, of a video. The `cropdetect` filter can work out the size of the bars. It prints a candidate in the form `crop=width:height:x:y` in the log, so pass that to `-vf` as it is.

## `pad`: add margins

Give `pad` the width and height after the margins are added and the position at which to place the original picture. The following example shrinks the width to 720 and then adds margins at the top and bottom to make a square.

```console
$ ffmpeg -v error -i input.mp4 -vf "scale=720:-2,pad=720:720:(ow-iw)/2:(oh-ih)/2" -c:a copy padded.mp4
$ ffprobe -v error -select_streams v:0 -show_entries stream=width,height -of csv=p=0 padded.mp4
720,720
```

`ow` and `oh` are the width and height after adding the margins, and `iw` and `ih` are the width and height before. `(ow-iw)/2:(oh-ih)/2` is the position that places the original picture in the center. The margins are filled with black. To change the color, write it fifth, as in `pad=720:720:(ow-iw)/2:(oh-ih)/2:white`.

## Fit into a fixed frame

Often you want to fit a video into 1920×1080 without knowing its aspect ratio. With the `force_original_aspect_ratio` option of `scale`, the filter calculates, while preserving the aspect ratio, either the size that fits inside the frame or the size that covers the frame.

To fit the video inside the frame and add margins where it falls short, combine `decrease` with `pad`.

```console
$ ffmpeg -v error -i input.mp4 -vf "scale=1080:1920:force_original_aspect_ratio=decrease,pad=1080:1920:(ow-iw)/2:(oh-ih)/2" -t 1 -an fit.mp4
$ ffprobe -v error -select_streams v:0 -show_entries stream=width,height -of csv=p=0 fit.mp4
1080,1920
```

To enlarge the video so that it covers the frame and cut off whatever sticks out, combine `increase` with `crop`.

```console
$ ffmpeg -v error -i input.mp4 -vf "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920" -t 1 -an fill.mp4
$ ffprobe -v error -select_streams v:0 -show_entries stream=width,height -of csv=p=0 fill.mp4
1080,1920
```

Both give a 1080×1920 portrait video. The former has large margins above and below the landscape picture, and the latter shows only the center of the picture filling the screen.

## Rotation and flipping

| Filter | What it does |
|---|---|
| `transpose=1` | Rotates 90 degrees clockwise |
| `transpose=2` | Rotates 90 degrees counterclockwise |
| `hflip` | Flips left and right |
| `vflip` | Flips top and bottom |

To rotate 180 degrees, chain `hflip,vflip`.

```console
$ ffmpeg -v error -i input.mp4 -vf "transpose=1" -t 1 -an rotated.mp4
$ ffprobe -v error -select_streams v:0 -show_entries stream=width,height -of csv=p=0 rotated.mp4
720,1280
```

A video shot on a smartphone sometimes does not have its picture rotated, and carries only the information "display it rotated". By default, `ffmpeg` follows this information and rotates the picture before passing it to the filters. So if you apply `transpose` on top of that for such a video, it rotates too far.
