# `setpts` / `atempo`: change the speed

You want to shorten a long recording of some work by playing it at double speed. You want to show a split-second motion in slow motion. To change the speed, you apply separate filters to the video and the audio: `setpts` for video and `atempo` for audio.

## `setpts`: change the video speed

`setpts` rewrites the timestamps of frames with an expression. `PTS` is the original timestamp, and if you write `0.5*PTS`, the timestamp of every frame is halved. The frames are packed into half the time, so the video plays at double speed.

```console
$ ffmpeg -v error -i input.mp4 -vf "setpts=0.5*PTS" -an fast.mp4
$ ffprobe -v error -show_entries format=duration:stream=r_frame_rate,nb_frames -of default=nw=1 fast.mp4
r_frame_rate=30/1
nb_frames=152
duration=5.066016
```

The 10-second video became 5 seconds. The value you multiply by is the reciprocal of the speed. Multiply by 0.5 for double speed, 0.25 for four times the speed, and 2 for half the speed.

The number of frames dropped from 300 to about half. Leaving the timestamps packed would give 60 frames per second, so `ffmpeg` dropped frames to keep the output frame rate at the original 30 frames per second.

For slow motion, the intervals between frames widen.

```console
$ ffmpeg -v error -i input.mp4 -vf "setpts=2*PTS" -an slow.mp4
$ ffprobe -v error -show_entries format=duration:stream=r_frame_rate,nb_frames -of default=nw=1 slow.mp4
r_frame_rate=15/1
nb_frames=300
duration=19.966667
```

The length became 20 seconds, but there are still 300 frames, and the frame rate fell to 15 frames per second. No pictures were added, so the motion looks jerky. If you want smooth slow motion, shoot at a high frame rate to begin with. A video shot at 60 frames per second still has 30 frames per second left when slowed to half speed.

## `atempo`: change the audio speed

`atempo` changes only the speed, without changing the pitch of the sound. The value is the speed factor, which is the opposite way round from `setpts`. For double speed, pass 2.

```console
$ ffmpeg -v error -i input.mp4 -vn -af "atempo=2" fast.m4a
$ ffprobe -v error -show_entries format=duration -of default=nw=1 fast.m4a
duration=5.006104
```

## Change video and audio together

For a video that has both video and audio, apply the two filters at the same time. If you mix up the factors, the lengths of the video and audio will not match.

```console
$ ffmpeg -v error -i input.mp4 -vf "setpts=0.5*PTS" -af "atempo=2" double.mp4
$ ffprobe -v error -show_entries stream=codec_type,duration -of csv=p=0 double.mp4
video,5.066667
audio,5.006104
```

| Speed | Video | Audio |
|---|---|---|
| 2× | `setpts=0.5*PTS` | `atempo=2` |
| 1.5× | `setpts=PTS/1.5` | `atempo=1.5` |
| Half | `setpts=2*PTS` | `atempo=0.5` |

If you write the video expression in the form `PTS/factor`, you can use the same number as for the audio, which makes it harder to mix them up.

The values you can pass to `atempo` range from 0.5 to 100. To go slower than 0.5, chain it, as in `atempo=0.5,atempo=0.5`.

If all you want is double speed, you can also just discard the audio. A fast-forwarded recording often does not need sound. In that case, add `-an` and apply only `setpts`.

## Reverse playback

`reverse` reverses the video and `areverse` reverses the audio.

```console
$ ffmpeg -v error -i input.mp4 -vf reverse -af areverse -t 3 reversed.mp4
```

**`reverse` loads all the frames into memory.** To output the last frame first, it has no choice but to wait until it has read everything. Applied to a long video, it uses up the memory. Cut out only the part you need with `-ss` and `-t` first, then reverse it.
