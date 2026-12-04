# `-frames:v` / `-update`: extract still images

You want to save the frame at the 3-second mark of a video as an image. Set the position with `-ss`, limit the frames to write to one with `-frames:v 1`, and make the output an image file name.

```console
$ ffmpeg -v error -ss 3 -i input.mp4 -frames:v 1 -update 1 frame.png
$ ffprobe -v error -show_entries stream=codec_name,width,height -of default=nw=1 frame.png
codec_name=png
width=1280
height=720
```

`-update 1` specifies that the output is written to a single file, not a numbered sequence. Without it, one image is still written, but a warning appears saying that the file name has no number part such as `%03d`.

Write `-ss` before `-i`. If you write it after, the input is decoded from the start up to the 3-second mark before the frame is written, so it takes time near the end of a long video.

## Format and quality

The output extension determines the format. PNG does not degrade the picture but is large, and JPEG is small but degrades it. Specify the JPEG quality with `-q:v`. It takes a value from 2 to 31, and the smaller the value, the higher the quality.

```console
$ ffmpeg -v error -ss 3 -i input.mp4 -frames:v 1 -update 1 -q:v 2 high.jpg
$ ffmpeg -v error -ss 3 -i input.mp4 -frames:v 1 -update 1 -q:v 15 low.jpg
$ ls -sh frame.png high.jpg low.jpg
160K frame.png
 68K high.jpg
 24K low.jpg
```

For WebP, make the extension `.webp`.

## Extract at regular intervals

If you put a number part in the output file name, one image is written for each frame. As it is, that would be 30 images per second, so thin them out with the `fps` filter. `fps=1` is one image per second.

```console
$ mkdir frames
$ ffmpeg -v error -i input.mp4 -vf fps=1 frames/%03d.png
$ ls frames
001.png
002.png
003.png
004.png
005.png
006.png
007.png
008.png
009.png
010.png
```

Ten images were extracted from the 10-second video. The numbers start at 1. For one image every 10 seconds, write `fps=1/10`; for one image every minute, write `fps=1/60`.

To make small JPEGs, chain `scale` and set the quality with `-q:v`.

```console
$ ffmpeg -v error -i input.mp4 -vf "fps=1,scale=320:-2" -q:v 3 frames/thumb%02d.jpg
$ ls frames | grep -c thumb
10
```

**Create the output directory beforehand.** `ffmpeg` does not create directories. If you specify a directory that does not exist, it stops with an error.

## Extract only keyframes

When you want images that represent the changes of scene, one approach is to extract only the keyframes. The input option `-skip_frame nokey` skips decoding everything except keyframes.

```console
$ ffmpeg -v error -skip_frame nokey -i input.mp4 -fps_mode passthrough key%02d.png
$ ls key*.png
key01.png
key02.png
```

`input.mp4` has two keyframes, so two images were written. Without `-fps_mode passthrough`, `ffmpeg` tries to keep the frame rate constant and fills the gaps with the same image.

Difference frames are not decoded, so this is much faster than examining every frame. It suits getting a quick idea of the content of a long video.
