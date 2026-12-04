# `-c copy`: repackage without re-encoding

You only want to turn an MP4 into an MKV, yet you wait many minutes for the conversion to finish. While you wait, `ffmpeg` is decoding the video frame by frame and encoding it again with the same codec. If all you want is to change the container, none of this work is needed.

With `-c copy`, `ffmpeg` does not decode the streams. It copies the packets, still compressed, into the new container. This is called stream copy.

![Re-encoding passes packets through a decoder and an encoder. With -c copy, packets go from the demuxer to the muxer as they are](../images/copy-vs-transcode.svg)

Here is a comparison of the two. `-stats` is an option that prints only the progress line, which `-v error` suppresses.

```console
$ ffmpeg -v error -stats -i input.mp4 reencoded.mkv
frame=  300 fps=124 q=-1.0 Lsize=    3682KiB time=00:00:10.00 bitrate=3016.7kbits/s speed=4.13x elapsed=0:00:02.42
$ ffmpeg -v error -stats -i input.mp4 -c copy copied.mkv
frame=  300 fps=0.0 q=-1.0 Lsize=    3968KiB time=00:00:10.00 bitrate=3249.0kbits/s speed=1.56e+03x elapsed=0:00:00.00
```

The `speed` field near the end of the line shows how fast the work ran, as a multiple of playback speed. `e+03` is notation for multiplying by 1000, and stream copy ran at more than 1500 times playback speed. Re-encoding took about two seconds for a 10-second video, while stream copy finished in an instant. The numbers change every time you run it, but the difference in orders of magnitude does not.

Besides speed, stream copy has another advantage: it causes no degradation. H.264 and AAC throw away a little of the original information each time they compress. Copying packets discards nothing, so the content is identical to the input.

## What stream copy cannot do

Because the packets are not decoded, you cannot do anything that modifies frames. Filters that resize, overlay text, or change the volume all require re-encoding. You cannot change the codec or lower the bitrate either.

Another constraint is that the output container must be able to hold the codec. WebM cannot hold H.264, so the following command fails.

```console
$ ffmpeg -v error -i input.mp4 -c copy output.webm
[webm @ 0x6525b3e82dc0] Only VP8 or VP9 or AV1 video and Vorbis or Opus audio and WebVTT subtitles are supported for WebM.
[out#0/webm @ 0x6525b3e83240] Could not write header (incorrect codec parameters ?): Invalid argument
```

**Even when the command fails, the output file is left behind.** An `output.webm` with no content has been created, so delete it.

```console
$ ls -sh output.webm
4.0K output.webm
$ rm output.webm
```

## Copy only the video or only the audio

`-c copy` applies to all streams. Write them separately, as `-c:v copy` and `-c:a copy`, and you can copy only one of the two. The following example leaves the video as it is and re-encodes only the audio as Opus.

```console
$ ffmpeg -v error -i input.mp4 -c:v copy -c:a libopus output.mkv
$ ffprobe -v error -show_entries stream=codec_type,codec_name -of csv=p=0 output.mkv
h264,video
opus,audio
```

Most of the time a video conversion takes goes to encoding the video. If you can copy the video, re-encoding the audio adds only a short wait.

When you cut out a range of time with stream copy, the cut can start at a position different from the one you specified. The reason and what to do about it are explained in [Keyframes and `-c copy`: why cuts land in the wrong place](../time/keyframes.md).
