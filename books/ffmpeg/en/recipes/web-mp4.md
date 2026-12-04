# Create an MP4 for the web

You want to put a screen recording, or a file exported from editing software, on a web page. You want a file that plays in any browser and on smartphones, starts playing while it loads, and is not too large.

As an example, convert `recording.mkv`, which was recorded in 4K.

```console
$ ffprobe -v error -select_streams v:0 -show_entries stream=codec_name,profile,pix_fmt,width,height -of default=nw=1 recording.mkv
codec_name=h264
profile=High 4:4:4 Predictive
width=3840
height=2160
pix_fmt=yuv444p
```

The codec is H.264, but the pixel format is `yuv444p` and the profile is `High 4:4:4 Predictive`. As it is, many devices cannot play it.

## Convert with one command

```console
$ ffmpeg -v error -i recording.mkv -vf "scale='min(1920,iw)':-2" -c:v libx264 -crf 23 -preset slow -pix_fmt yuv420p -c:a aac -b:a 128k -movflags +faststart web.mp4
$ ffprobe -v error -show_entries stream=codec_name,profile,pix_fmt,width,height -of default=nw=1 web.mp4
codec_name=h264
profile=High
width=1920
height=1080
pix_fmt=yuv420p
codec_name=aac
profile=LC
$ ls -sh recording.mkv web.mp4
 25M recording.mkv
772K web.mp4
```

Each option has its own role.

| Option | Role |
|---|---|
| `-vf "scale='min(1920,iw)':-2"` | Shrinks the width to 1920 if it exceeds 1920. Leaves it alone otherwise |
| `-c:v libx264` | Makes the video H.264, which plays everywhere |
| `-crf 23` | Sets the quality. If the file is too large, try 26; if it looks coarse, try 20 |
| `-preset slow` | Spends time to make the file smaller. The file is made once and distributed many times, so slow is fine |
| `-pix_fmt yuv420p` | Uses a pixel format that devices support |
| `-c:a aac -b:a 128k` | Makes the audio AAC |
| `-movflags +faststart` | Lets playback start while the file is still loading |

The `min(1920,iw)` written as the width of `scale` is an expression that picks the smaller of 1920 and the width of the input. It contains a `,`, so it is enclosed in `'`. This form avoids forcibly enlarging a small video, so you can use the same command for any input.

Each is explained in detail in [`libx264` / `libx265`: set quality with `-crf` and `-preset`](../video/x264.md) and [`-pix_fmt` / `-movflags +faststart`: make an MP4 that plays anywhere](../video/compat.md).

## When there is no audio

This command can be used as it is even for a video with no audio. `-c:a` and `-b:a` do nothing when there is no audio stream. Conversely, when you do not want audio in the output, replace `-c:a aac -b:a 128k` with `-an`.

## Create a poster image

With the `poster` attribute, a `<video>` element can specify an image to display until playback starts. Cut out the frame at the 1-second mark of the video and use it as the poster.

```console
$ ffmpeg -v error -ss 1 -i web.mp4 -frames:v 1 -update 1 -q:v 3 poster.jpg
```

The HTML looks like this.

```html
<video src="web.mp4" poster="poster.jpg" controls preload="metadata"></video>
```

## When you want it even smaller

If H.264 is not enough, you can also prepare the same video in AV1 and serve that one to browsers that support it.

```console
$ ffmpeg -v error -i recording.mkv -vf "scale='min(1920,iw)':-2" -c:v libsvtav1 -crf 32 -preset 6 -pix_fmt yuv420p -c:a libopus -b:a 96k web.webm 2>/dev/null
$ ls -sh web.mp4 web.webm
772K web.mp4
592K web.webm
```

If you place `<source>` elements inside the `<video>` element, the browser goes through them from the top and picks the first one it can play.

```html
<video poster="poster.jpg" controls preload="metadata">
  <source src="web.webm" type="video/webm">
  <source src="web.mp4" type="video/mp4">
</video>
```
