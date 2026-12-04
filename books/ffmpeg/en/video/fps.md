# `-r` / `-fps_mode`: change the frame rate

You recorded the screen at 60 frames per second and want to bring it down to 30 frames per second to make the file smaller. The frame rate is the number of frames per second. If you halve it, the number of frames to encode is halved too.

If you write `-r` as an output option, `ffmpeg` drops or duplicates frames to match the frame rate you specify.

```console
$ ffmpeg -v error -i input.mp4 -r 15 -an r15.mp4
$ ffprobe -v error -show_entries stream=r_frame_rate,nb_frames:format=duration -of default=nw=1 r15.mp4
r_frame_rate=15/1
nb_frames=152
duration=10.133008
```

Video that was 30 frames per second is now 15 frames per second. The length stays at almost 10 seconds, and every other frame has been discarded. Conversely, if you specify a larger value, the same frames are duplicated.

```console
$ ffmpeg -v error -i input.mp4 -r 60 -an r60.mp4
$ ffprobe -v error -show_entries stream=r_frame_rate,nb_frames:format=duration -of default=nw=1 r60.mp4
r_frame_rate=60/1
nb_frames=600
duration=10.000000
```

The frames increased to 600, but they are just the same picture twice in a row, so the motion does not become smoother.

## The `fps` filter

The `fps` filter can do the same thing.

```console
$ ffmpeg -v error -i input.mp4 -vf fps=15 -an f15.mp4
$ ffprobe -v error -show_entries stream=r_frame_rate,nb_frames -of default=nw=1 f15.mp4
r_frame_rate=15/1
nb_frames=150
```

`-r` matches the frames after all the filters have run, just before encoding. The `fps` filter can be placed at any position in a chain of filters. Dropping frames before a heavy operation makes that operation proportionally faster. When you combine it with other filters, the `fps` filter is easier to handle.

## `-r` on an input means something else

**If you write `-r` before `-i`, it changes the playback speed instead of dropping frames.** As an input option, `-r` ignores the timestamps recorded in the file and is an instruction to read it again as "something shot at this frame rate".

```console
$ ffmpeg -v error -r 60 -i input.mp4 -an in60.mp4
$ ffprobe -v error -show_entries stream=r_frame_rate,nb_frames:format=duration -of default=nw=1 in60.mp4
r_frame_rate=60/1
nb_frames=300
duration=5.000000
```

There are still 300 frames, and the length became 5 seconds. The 300 frames shot at 30 frames per second were read as 60 frames per second, so it plays at double speed. If all you want is to lower the frame rate, write `-r` on the output side.

When you read a numbered image sequence, specify the frame rate with `-framerate`, not `-r`. This is explained in [`-framerate` / `-pattern_type`: make a video from numbered images](../stills/sequence.md).

## `-fps_mode`: inputs with a variable frame rate

Recordings made on smartphones, and screen recordings, sometimes have uneven intervals between frames. This is called a variable frame rate. `-fps_mode` decides how the timestamps of such an input are handled.

| Value | Behavior |
|---|---|
| `cfr` | Duplicates or drops frames to match a constant frame rate |
| `vfr` | Passes timestamps through as they are. Drops frames only when frames with the same timestamp overlap |
| `passthrough` | Passes everything through without touching the timestamps |
| `auto` | The default. Chooses `cfr` or `vfr` to suit the output container |

Some editing software gets video and audio out of sync when it reads a variable-frame-rate video. In that case, set the frame rate with `-r`, fix it to a constant rate with `-fps_mode cfr`, and then hand the file over.

```console
$ ffmpeg -v error -i input.mp4 -r 30 -fps_mode cfr -c:a copy cfr.mp4
$ ffprobe -v error -select_streams v -show_entries stream=r_frame_rate,avg_frame_rate -of default=nw=1 cfr.mp4
r_frame_rate=30/1
avg_frame_rate=30/1
```

If `r_frame_rate` and `avg_frame_rate` have the same value, the frame rate is constant. A video in which the two disagree is quite likely to have a variable frame rate.

The same setting used to be written with `-vsync`. `-vsync` has been removed and is not recognized in 9.1.

```console
$ ffmpeg -v error -i input.mp4 -vsync cfr -an old.mp4
Unrecognized option 'vsync'.
Error splitting the argument list: Option not found
```

If a command from an older explanation stops with this error, rewrite `-vsync` as `-fps_mode`. The values `0`, `1`, and `2` correspond to `passthrough`, `cfr`, and `vfr`, respectively.
