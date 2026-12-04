# Keyframes and `-c copy`: why cuts land in the wrong place

At the end of [`-ss` / `-t` / `-to`: cut out a range](trim.md), cutting 3 seconds from the 4-second mark with stream copy produced a 7-second video. This is not a bug in `ffmpeg`. It is a constraint that comes from how video compression works.

## Keyframes

Video codecs such as H.264 record most frames as "differences from the frames before and after". Differences alone do not make a picture, so here and there the codec places a frame from which a complete picture can be restored on its own. This is called a keyframe. Playback can start only from a keyframe.

You can find where the keyframes of `input.mp4` are by displaying the packets with `ffprobe`. The ones marked with `K` are keyframes.

```console
$ ffprobe -v error -select_streams v -show_entries packet=pts_time,flags -of csv=p=0 input.mp4 | grep K
0.000000,K__
8.333333,K__
```

This 10-second video has only two keyframes, at 0 seconds and 8.33 seconds. By default, libx264 places a keyframe at intervals of at most 250 frames. At 30 frames per second, that is one every 8.33 seconds.

## What happens with stream copy

You want to start cutting at the 4-second mark, but the frame at 4 seconds is a difference frame. When re-encoding, `ffmpeg` can decode from the keyframe at 0 seconds to build the picture at 4 seconds and encode afresh from there. Stream copy cannot rebuild packets, so it has to copy from the keyframe before 4 seconds, that is, from the packet at 0 seconds.

![Re-encoding starts at the specified position; -c copy starts at the preceding keyframe](../images/seek-keyframes.svg)

The result is the 7-second video. The video contains 212 frames, from 0 seconds to 7 seconds.

```console
$ ffmpeg -v error -ss 4 -i input.mp4 -t 3 -c copy fast.mkv
$ ffprobe -v error -show_entries format=duration -of csv=p=0 fast.mkv
7.066000
$ ffprobe -v error -select_streams v -count_packets -show_entries stream=nb_read_packets -of csv=p=0 fast.mkv
212
```

With MP4 as the output, things look a little different.

```console
$ ffmpeg -v error -ss 4 -i input.mp4 -t 3 -c copy fast.mp4
$ ffprobe -v error -show_entries format=duration -of csv=p=0 fast.mp4
3.066667
$ ffprobe -v error -select_streams v -count_packets -show_entries stream=nb_read_packets -of csv=p=0 fast.mp4
212
```

The length is displayed as a little over 3 seconds, but the same 212 video packets are inside. MP4 can record an instruction that says "start playback from here", so `ffmpeg` marks the file so that the extra 4 seconds are not played. A player that follows this instruction plays from the 4-second mark, but a player that does not follow it plays from 0 seconds. The file size also corresponds to 7 seconds of video.

## Writing `-ss` on the output side can make the video disappear

A stream copy with `-ss` written as an output option drifts in the opposite direction. It discards video packets up to the first keyframe after the specified position.

```console
$ ffmpeg -v error -i input.mp4 -ss 4 -t 3 -c copy late.mp4
$ ffprobe -v error -show_entries stream=codec_type,codec_name -of csv=p=0 late.mp4
aac,audio
```

**The video stream is gone.** The first keyframe after 4 seconds is at 8.33 seconds, and the range to be cut out, 4 to 7 seconds, contains none. All the video packets were discarded and only the audio remained. No error or warning appears, so after cutting with stream copy, check the contents with `ffprobe`.

## What to do

To cut exactly at the specified position, you have no choice but to re-encode. To preserve picture quality, use a smaller `-crf`, described in [`libx264` / `libx265`: set quality with `-crf` and `-preset`](../video/x264.md). Audio is not subject to the keyframe constraint, so you can copy it with `-c:a copy`.

```console
$ ffmpeg -v error -ss 4 -i input.mp4 -t 3 -c:v libx264 -crf 18 -c:a copy exact.mp4
$ ffprobe -v error -show_entries format=duration -of csv=p=0 exact.mp4
3.018667
```

If you can tolerate some drift, stay with stream copy and cut at positions where keyframes are. For footage that you know you will cut and paste later, it helps to shorten the keyframe interval with `-g` when you encode. `-g 30` places a keyframe every 30 frames.

```console
$ ffmpeg -v error -i input.mp4 -c:v libx264 -g 30 -c:a copy dense.mp4
$ ffprobe -v error -select_streams v -show_entries packet=pts_time,flags -of csv=p=0 dense.mp4 | grep K | head -5
0.000000,K__
1.000000,K__
2.000000,K__
3.000000,K__
4.000000,K__
$ ffmpeg -v error -ss 4 -i dense.mp4 -t 3 -c copy fast2.mkv
$ ffprobe -v error -show_entries format=duration -of csv=p=0 fast2.mkv
3.187000
```

There is a keyframe every second, so the cut from the 4-second mark came out at almost 3 seconds. A keyframe is larger than a difference frame, so shortening the interval makes the file larger.
