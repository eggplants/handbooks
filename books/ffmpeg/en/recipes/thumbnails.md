# Create thumbnails and contact sheets

You want small images to line up in a list of videos. You want to survey the content of a long video in a single image. Both involve extracting frames from a video and processing them, and are applications of [`-frames:v` / `-update`: extract still images](../stills/extract.md).

## Create a single thumbnail

Choose a position, extract one frame, and shrink it.

```console
$ ffmpeg -v error -ss 3 -i input.mp4 -vf "scale=320:-2" -frames:v 1 -update 1 -q:v 3 thumb.jpg
$ ffprobe -v error -show_entries stream=width,height -of csv=p=0:s=x thumb.jpg
320x180
```

If you fix the position in advance, you may hit a pitch-black scene or a blurred frame in the middle of a scene change. The `thumbnail` filter compares a specified number of frames and picks the most representative one among them.

```console
$ ffmpeg -v error -i input.mp4 -vf "thumbnail=100,scale=320:-2" -frames:v 1 -update 1 -q:v 3 auto.jpg
```

`thumbnail=100` picks one frame from the first 100 frames. The larger the number, the wider the range it can choose from, but the more memory and time it uses.

When you want to set the position as a proportion of the length of the video, check the length with `ffprobe` and calculate. The following example uses the position 30 percent of the way through.

```console
$ t=$(ffprobe -v error -show_entries format=duration -of default=nw=1:nk=1 input.mp4 | awk '{ print $1 * 0.3 }'); echo "$t"; ffmpeg -v error -ss "$t" -i input.mp4 -vf "scale=320:-2" -frames:v 1 -update 1 -q:v 3 percent.jpg
3
```

## Create a contact sheet

Frames extracted at regular intervals and arranged in a single image are called a contact sheet. The `tile` filter arranges the incoming frames in a grid.

```console
$ ffmpeg -v error -i input.mp4 -vf "fps=1,scale=320:-2,tile=5x2" -frames:v 1 -update 1 sheet.png
$ ffprobe -v error -show_entries stream=width,height -of csv=p=0:s=x sheet.png
1600x360
```

The filter has three stages.

1. `fps=1`: extracts one frame per second.
2. `scale=320:-2`: shrinks to a width of 320.
3. `tile=5x2`: arranges the frames 5 across and 2 down to make a single image.

Ten frames were extracted from the 10-second video and arranged in a 5×2 grid, which gave an image of 1600×360.

### Add timestamps and spacing

Putting a time on each frame and leaving margins between frames makes the sheet easier to read.

```console
$ ffmpeg -v error -i input.mp4 -vf "fps=1,scale=320:-2,drawtext=text='%{pts\:hms}':fontcolor=white:fontsize=20:x=6:y=h-th-6:box=1:boxcolor=black@0.6,tile=5x2:margin=8:padding=8:color=white" -frames:v 1 -update 1 sheet2.png
```

![A contact sheet with 10 frames arranged 5×2, each with the time at its bottom left](../images/contact-sheet.png)

`drawtext` is placed before `tile`, so the time is drawn on each frame before they are arranged. The `margin` of `tile` is the outer margin, `padding` is the margin between frames, and `color` is the color of the margins.

### Fit the length of the video

Often you want to fix the number of frames and vary the interval to suit the length of the video. Divide the length by the number of frames and pass the result to `fps`. The following example makes 12 frames, 4×3, from a video of any length.

```console
$ d=$(ffprobe -v error -show_entries format=duration -of default=nw=1:nk=1 input.mp4); ffmpeg -v error -i input.mp4 -vf "fps=12/$d,scale=320:-2,tile=4x3" -frames:v 1 -update 1 sheet3.png
$ ffprobe -v error -show_entries stream=width,height -of csv=p=0:s=x sheet3.png
1280x540
```

`fps=12/10.000000` specifies 12 frames over 10 seconds. You can write a fraction for `fps` like this.

## Create many at regular intervals

When you need a large number of thumbnails at regular intervals, like the small images that appear when you hover the mouse over a seek bar, write them out as a numbered sequence.

```console
$ mkdir thumbs
$ ffmpeg -v error -i input.mp4 -vf "fps=1/2,scale=160:-2" -q:v 5 thumbs/%03d.jpg
$ ls thumbs
001.jpg
002.jpg
003.jpg
004.jpg
005.jpg
```

`fps=1/2` is one image every 2 seconds. Another approach is to combine them with `tile` into one large image and have the displaying side cut out the parts it needs.
