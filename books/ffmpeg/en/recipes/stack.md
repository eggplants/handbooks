# `hstack` / `xstack`: arrange videos side by side

You want to compare the results before and after changing the encoding settings, side by side. You want to fit the pictures from four cameras onto one screen. There are three filters for arranging video: `hstack`, which places videos horizontally; `vstack`, which places them vertically; and `xstack`, which places them in an arbitrary layout.

As something to compare against, prepare a color-bar video.

```console
$ ffmpeg -v error -f lavfi -i smptebars=size=1280x720:rate=30 -f lavfi -i sine=frequency=880:sample_rate=48000 -t 10 -ac 2 other.mp4
```

## `hstack` / `vstack`: arrange horizontally and vertically

```console
$ ffmpeg -v error -i input.mp4 -i other.mp4 -filter_complex "[0:v][1:v]hstack" -map 0:a -c:a copy side.mp4
$ ffprobe -v error -select_streams v:0 -show_entries stream=width,height -of csv=p=0:s=x side.mp4
2560x720
```

Two 1280×720 videos sit side by side, making 2560×720. The audio is selected from the first input with `-map 0:a`. Change to `vstack` and they stack vertically, making 1280×1440. When arranging three or more, specify the number with `hstack=inputs=3`, for example.

**`hstack` fails unless the heights match, and `vstack` fails unless the widths match.**

```console
$ ffmpeg -v error -f lavfi -i smptebars=size=640x360:rate=30 -t 10 small.mp4
$ ffmpeg -v error -i input.mp4 -i small.mp4 -filter_complex "[0:v][1:v]hstack" -an bad.mp4 2>&1 | head -1
[Parsed_hstack_0 @ 0x770444002680] Input 1 height 360 does not match input 0 height 720.
```

Videos of different sizes should be matched with `scale` first and then arranged. When the arrangement would make the picture too large, shrink the videos first as well.

```console
$ ffmpeg -v error -i input.mp4 -i small.mp4 -filter_complex "[0:v]scale=640:360[l];[1:v]scale=640:360[r];[l][r]hstack" -an fixed.mp4
$ ffprobe -v error -select_streams v:0 -show_entries stream=width,height -of csv=p=0:s=x fixed.mp4
1280x360
```

## Compare the before and after of the same video

Placing two encodes made with different settings side by side makes it easy to check the difference in picture quality. To put one in the left half and the other in the right half, cut each in half with `crop` and then arrange them.

```console
$ ffmpeg -v error -i input.mp4 -c:v libx264 -crf 18 -an high.mp4
$ ffmpeg -v error -i input.mp4 -c:v libx264 -crf 40 -an low.mp4
$ ffmpeg -v error -i high.mp4 -i low.mp4 -filter_complex "[0:v]crop=iw/2:ih:0:0[l];[1:v]crop=iw/2:ih:iw/2:0[r];[l][r]hstack" compare.mp4
$ ffprobe -v error -select_streams v:0 -show_entries stream=width,height -of csv=p=0:s=x compare.mp4
1280x720
```

`crop=iw/2:ih:0:0` cuts out the left half and `crop=iw/2:ih:iw/2:0` cuts out the right half. The result is 1280×720, the same as the original, and the video is high quality on the left and low quality on the right, with the center as the boundary.

## `xstack`: arrange in a grid

To arrange in 2×2, you can also combine `hstack` and `vstack`, but with `xstack` you can write it in one go. In `layout`, list the top left position of each video, separated by `|`.

```console
$ ffmpeg -v error -i input.mp4 -i other.mp4 -filter_complex "[0:v]scale=640:360[a];[1:v]scale=640:360[b];[0:v]scale=640:360,hflip[c];[1:v]scale=640:360,negate[d];[a][b][c][d]xstack=inputs=4:layout=0_0|w0_0|0_h0|w0_h0" -an grid.mp4
$ ffprobe -v error -select_streams v:0 -show_entries stream=width,height -of csv=p=0:s=x grid.mp4
1280x720
```

![A screen with four videos arranged 2×2](../images/stack-result.png)

In the example, a left-right flipped version and a color-inverted version of the two videos are made, to get four. The same inputs are used twice, but a label that points directly at an input, such as `[0:v]`, may be used any number of times.

Write a position in the form `x_y`; `w0` and `h0` stand for the width and height of the first video.

| Position | Meaning |
|---|---|
| `0_0` | Top left |
| `w0_0` | Right by the width of the first video. Top right |
| `0_h0` | Down by the height of the first video. Bottom left |
| `w0_h0` | Bottom right |

You can add with `+`, so write the third column as `w0+w1_0`. If all the videos are the same size, it is enough to write `xstack=inputs=4:grid=2x2`.

## Length and audio

If the videos being arranged differ in length, by default the output continues to match the longest. A video that ends first stays frozen on its last frame. To cut to the shortest, specify `hstack=shortest=1`, for example.

Audio is not mixed automatically. Either select one of them with `-map`, or mix them with `amix`.

```console
$ ffmpeg -v error -i input.mp4 -i other.mp4 -filter_complex "[0:v][1:v]hstack[v];[0:a][1:a]amix=inputs=2[a]" -map "[v]" -map "[a]" both.mp4
$ ffprobe -v error -show_entries stream=codec_type -of csv=p=0 both.mp4
video
audio
```
