# `-framerate` / `-pattern_type`: make a video from numbered images

You have several hundred photos from a fixed camera. Or rendered images sit in a row as numbered files. To turn them into one video, pass the numbered file name as the input.

As an example, use the ten PNG images extracted in [`-frames:v` / `-update`: extract still images](extract.md).

```console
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

Write the number part of the input file name as `%03d`. `-framerate` is an input option that sets how many images are shown per second.

```console
$ ffmpeg -v error -framerate 2 -i frames/%03d.png -c:v libx264 -pix_fmt yuv420p slideshow.mp4
$ ffprobe -v error -show_entries stream=r_frame_rate,nb_frames:format=duration -of default=nw=1 slideshow.mp4
r_frame_rate=2/1
nb_frames=10
duration=5.000000
```

The 10 images are shown at 2 per second, so the video is 5 seconds long. `-pix_fmt yuv420p` is added because encoding with the PNG's pixel format makes the file unplayable on some devices. The reason was explained in [`-pix_fmt` / `-movflags +faststart`: make an MP4 that plays anywhere](../video/compat.md).

## If you forget `-framerate`

**Without `-framerate`, the images are read as 25 per second.**

```console
$ ffmpeg -v error -i frames/%03d.png -c:v libx264 -pix_fmt yuv420p default.mp4
$ ffprobe -v error -show_entries stream=r_frame_rate:format=duration -of default=nw=1 default.mp4
r_frame_rate=25/1
duration=0.400000
```

The result is a video in which the 10 images flash by in 0.4 seconds. If you meant to make a slideshow and it ends in an instant, this is the cause.

## Set the output frame rate separately

A video at 2 frames per second does not play well on some players. To raise the frame rate of the video while keeping the speed at which the images are shown, write `-r` on the output side.

```console
$ ffmpeg -v error -framerate 2 -i frames/%03d.png -c:v libx264 -r 30 -pix_fmt yuv420p smooth.mp4
$ ffprobe -v error -show_entries stream=r_frame_rate,nb_frames:format=duration -of default=nw=1 smooth.mp4
r_frame_rate=30/1
nb_frames=150
duration=5.000000
```

The length stays at 5 seconds, and there are now 150 frames. Each image has been duplicated for 15 frames. Keep the two apart: the input `-framerate` sets the speed at which images are shown, and the output `-r` sets the frame rate of the video.

## When the numbering does not start at 1

`ffmpeg` automatically finds a sequence whose numbering starts at any of 0 to 4. When it starts at a larger number, specify the first number with `-start_number`.

```console
$ ffmpeg -v error -framerate 2 -start_number 5 -i frames/%03d.png -c:v libx264 -pix_fmt yuv420p from5.mp4
$ ffprobe -v error -show_entries stream=nb_frames -of default=nw=1 from5.mp4
nb_frames=6
```

The six images from number 5 to number 10 were read. If numbers are skipped partway through, `ffmpeg` stops reading at that point.

## `-pattern_type glob`: file names that are not sequential

When file names do not carry regular numbers, you can specify them with a wildcard. Add `-pattern_type glob` and enclose the pattern in quotes.

```console
$ ffmpeg -v error -framerate 2 -pattern_type glob -i "frames/*.png" -c:v libx264 -pix_fmt yuv420p globbed.mp4
$ ffprobe -v error -show_entries format=duration -of default=nw=1 globbed.mp4
duration=5.000000
```

The files are read in the order of their names. If you do not enclose the pattern in quotes, the shell expands it first, and the second and later file names are treated as outputs. This feature cannot be used on Windows.

If the images are not all the same size, the encoder stops partway through, or the second and later images are enlarged or shrunk to match the size of the first. Make the sizes the same beforehand with `scale` and `pad`.

## Make a video from one image and audio

You want to upload an audio-only recording to a service that accepts only video. Make a video that keeps showing a single image for the length of the audio.

```console
$ ffmpeg -v error -i input.mp4 -vn audio.wav
$ ffmpeg -v error -loop 1 -framerate 1 -i frames/003.png -i audio.wav -c:v libx264 -tune stillimage -pix_fmt yuv420p -c:a aac -shortest still.mp4
$ ffprobe -v error -show_entries format=duration -of default=nw=1 still.mp4
duration=10.000000
$ ls -sh still.mp4
220K still.mp4
```

`-loop 1` is an input option that reads the image repeatedly without end. `-framerate 1` makes it one image per second, which reduces the number of frames to encode. `-shortest` ends the output when the shorter input, the audio, ends. `-tune stillimage` is a libx264 adjustment for video with no motion.
