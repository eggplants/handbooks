# `palettegen` / `paletteuse`: make a GIF

You want to paste a short video that demonstrates the steps of an operation into a README or a chat. If the place you are pasting it into does not support video, GIF is the only option. Making a GIF with `ffmpeg` is easy: make the output extension `.gif`.

```console
$ ffmpeg -v error -i input.mp4 -vf "fps=10,scale=480:-2" -t 5 plain.gif
$ ls -sh plain.gif
432K plain.gif
```

GIF compresses inefficiently, so left alone it becomes huge. Here the frame rate was lowered to 10 frames per second, the width to 480 pixels, and the length limited to 5 seconds. Reducing these three is the basic approach to making a GIF.

## The 256-color limit

A single GIF image can use at most 256 colors. The table that fixes which 256 colors to use is called a palette. Unless told otherwise, `ffmpeg` uses the same general-purpose palette for every video. That spends palette slots on colors that never appear in the video, so gradients are prone to banding and colors to graininess.

If you make a palette that suits the video and then convert, the colors are reproduced better.

![palettegen builds a 256-color palette from the video, and paletteuse uses that palette to replace the video's colors with GIF colors](../images/gif-palette.svg)

The `palettegen` filter looks at the whole video and builds the palette from the most frequently used colors. The `paletteuse` filter takes the video and the palette and replaces the colors in the video with the colors of the palette.

## Make it with one command

Divide the video into two with `split`, build a palette from one, and apply that palette to the other.

```console
$ ffmpeg -v error -i input.mp4 -vf "fps=10,scale=480:-2,split[a][b];[a]palettegen[p];[b][p]paletteuse" -t 5 good.gif
$ ls -sh plain.gif good.gif
744K good.gif
432K plain.gif
```

The contents of `-vf` consist of the following three parts.

1. `fps=10,scale=480:-2,split[a][b]`: lowers the frame rate and size, then divides the video into `a` and `b`.
2. `[a]palettegen[p]`: builds a palette from `a` and calls it `p`.
3. `[b][p]paletteuse`: applies the palette `p` to `b`.

Labels and `;` can be used inside `-vf` as well. As long as there is one input at the start and one output at the end, branching in the middle is fine.

**Making a palette does not make the file smaller.** In this example it actually got larger. The purpose of the palette is color reproduction; to reduce the size, cut the frame rate, the dimensions, and the length.

## Save the palette as an image

A palette can be saved as a 16×16 image. When you want to reuse the same palette for several GIFs, run the process in two steps.

```console
$ ffmpeg -v error -i input.mp4 -vf "fps=10,scale=480:-2,palettegen" -update 1 palette.png
$ ffprobe -v error -show_entries stream=width,height -of default=nw=1 palette.png
width=16
height=16
$ ffmpeg -v error -i input.mp4 -i palette.png -filter_complex "[0:v]fps=10,scale=480:-2[v];[v][1:v]paletteuse" -t 5 twostep.gif
```

The second run has two inputs, so you write it with `-filter_complex`.

## Options to tune

| Setting | Meaning |
|---|---|
| `palettegen=max_colors=64` | Reduces the number of colors in the palette. The file gets smaller and the colors coarser |
| `palettegen=stats_mode=diff` | Gives priority to the colors of the moving parts. Suited to screen recordings in which the background does not move |
| `paletteuse=dither=bayer` | Changes how colors are replaced. The file tends to be smaller than with the default, but a pattern becomes visible |
| `-loop 0` | Repeats endlessly (the default). `-loop -1` does not repeat |

## Instead of GIF

If the place you are pasting into supports it, a video is much smaller than a GIF. Compare by making the same content into an H.264 MP4.

```console
$ ffmpeg -v error -i input.mp4 -vf "fps=10,scale=480:-2" -t 5 -an -pix_fmt yuv420p -movflags +faststart small.mp4
$ ls -sh good.gif small.mp4
744K good.gif
116K small.mp4
```

Animated WebP is also smaller than GIF. Make the output extension `.webp` and add `-loop 0`.

```console
$ ffmpeg -v error -i input.mp4 -vf "fps=10,scale=480:-2" -t 5 -loop 0 anim.webp
$ ls -sh good.gif anim.webp
280K anim.webp
744K good.gif
```
