# `-pix_fmt` / `-movflags +faststart`: make an MP4 that plays anywhere

An MP4 made with `ffmpeg` plays on your own computer but shows only black on a smartphone. Put it on a web page and playback does not start until the whole file has loaded. The codec, H.264, is the right one. Problems like these arise from settings one level finer than the name of the codec.

## `-pix_fmt yuv420p`: standardize how color is stored

A pixel format describes how the color of a single pixel is recorded. The most widely used format in video is `yuv420p`, which records brightness for every pixel and color for every 2×2 block of pixels. Most hardware decoders can handle only this format for H.264.

`ffmpeg` tries to keep the pixel format of the input as far as possible. If you pass an input that holds color for every pixel, such as a screen recording or a sequence of PNG images, to libx264 as it is, you get H.264 in `yuv444p`.

```console
$ ffmpeg -v error -f lavfi -i testsrc2=size=640x360:rate=30 -t 2 -pix_fmt yuv444p -c:v libx264 y444.mp4
$ ffprobe -v error -show_entries stream=profile,pix_fmt -of default=nw=1 y444.mp4
profile=High 4:4:4 Predictive
pix_fmt=yuv444p
```

The profile is `High 4:4:4 Predictive`. A player that decodes in software can open it, but it often cannot be played on smartphones or TVs. If you specify `-pix_fmt yuv420p` on the output, the pixel format is converted first and the video is encoded afterward.

```console
$ ffmpeg -v error -i y444.mp4 -pix_fmt yuv420p y420.mp4
$ ffprobe -v error -show_entries stream=profile,pix_fmt -of default=nw=1 y420.mp4
profile=High
pix_fmt=yuv420p
```

If the input is a video shot with a camera or smartphone, it is usually `yuv420p` from the start and you do not need to specify it. When the input is an image or a screen recording, or in a script where you do not know what the input will be, it is safe to add it.

## `-movflags +faststart`: allow playback while loading

An MP4 consists of the video and audio data itself (`mdat`) and an index (`moov`) that records what is where in it. `ffmpeg` builds the index after it finishes writing the data, so the index is placed at the end of the file.

```console
$ ffprobe -v trace input.mp4 2>&1 | grep -o "type:'[a-z]*' parent:'root'"
type:'ftyp' parent:'root'
type:'free' parent:'root'
type:'mdat' parent:'root'
type:'moov' parent:'root'
```

`moov` comes after `mdat`. If a browser loads the file from the start in order, the index arrives last, and playback cannot begin until then. With `-movflags +faststart`, `ffmpeg` moves the index to the front after it finishes writing.

```console
$ ffmpeg -v error -i input.mp4 -c copy -movflags +faststart web.mp4
$ ffprobe -v trace web.mp4 2>&1 | grep -o "type:'[a-z]*' parent:'root'"
type:'ftyp' parent:'root'
type:'moov' parent:'root'
type:'free' parent:'root'
type:'mdat' parent:'root'
```

`moov` now comes before `mdat`. The contents are unchanged, so for an MP4 you already have, it is enough to run it again with `-c copy`. You can always add it to an MP4 that goes on the web. Moving the index means rewriting the file, so for a large file it takes a little time at the end.

## `-profile:v` / `-level`: target older devices

H.264 has profiles, which define the range of features that may be used, and levels, which define limits on resolution and bitrate. Older devices support only a limited set of profiles and levels.

```console
$ ffmpeg -v error -i input.mp4 -c:v libx264 -profile:v main -level 4.0 -an main.mp4
$ ffprobe -v error -show_entries stream=profile,level -of default=nw=1 main.mp4
profile=Main
level=40
```

libx264 chooses its default automatically to suit the input. For 8-bit `yuv420p` it is `High`, which devices made in the last dozen or so years can almost always play. Lower it to `main` or `baseline` only when you find that a particular older device cannot play the file.

## `-tag:v hvc1`: play H.265 on Apple devices

When H.265 goes into an MP4, `ffmpeg` writes the codec identifier as `hev1`. Apple devices and software sometimes play only files marked `hvc1`. You can change the identifier with `-tag:v hvc1`.

```console
$ ffmpeg -v error -i input.mp4 -c:v libx265 -t 2 -an default.mp4
$ ffmpeg -v error -i input.mp4 -c:v libx265 -t 2 -tag:v hvc1 -an apple.mp4
$ ffprobe -v error -show_entries stream=codec_tag_string -of default=nw=1 default.mp4
codec_tag_string=hev1
$ ffprobe -v error -show_entries stream=codec_tag_string -of default=nw=1 apple.mp4
codec_tag_string=hvc1
```

A one-line command for the web that combines these settings is in [Create an MP4 for the web](../recipes/web-mp4.md).
