# `ffplay`: play to check

You have written a filter expression but cannot tell whether the position is right. Encoding each time to check, and then opening the resulting file in a player, is a lot of trouble. `ffplay` is a simple player that comes with FFmpeg. It uses the same libraries as `ffmpeg`, so it can play anything `ffmpeg` can read, and it applies filters with the same syntax.

`ffplay` opens a window and plays sound, so it does not work in an environment without a display. The environment used for this book has no display, so the commands on this page were not run. They show only the syntax.

```console
$ ffplay input.mp4
```

A window opens and playback starts, and the window stays open even after playback reaches the end. To have it close automatically at the end, add `-autoexit`.

## Keyboard controls

| Key | Action |
|---|---|
| `q`, `Esc` | Quit |
| `Space`, `p` | Pause and resume |
| `f` | Switch to full screen and back |
| `←`, `→` | Go back or forward 10 seconds |
| `↓`, `↑` | Go back or forward 1 minute |
| `s` | Advance one frame and stop |
| `m` | Mute and unmute |
| `9`, `0` | Lower and raise the volume |
| `a`, `v`, `t` | Switch the audio, video, and subtitle streams |

Right-clicking in the window jumps to the position that corresponds to where you clicked, as a fraction of the window width.

## Try out filters

`-vf` and `-af` work with the same syntax as in `ffmpeg`. You can see the result on the spot, without waiting for encoding.

```console
$ ffplay -vf "crop=720:720" input.mp4
$ ffplay -vf "drawtext=text='%{pts\:hms}':fontsize=48:fontcolor=white:x=w-tw-40:y=h-th-40" input.mp4
$ ffplay -af "volume=0.5" input.mp4
```

You can work like this: change the expression a little at a time to check how it looks, and when it is settled, copy the same expression into the `-vf` of `ffmpeg`. `ffplay` has no `-filter_complex`, so you cannot try processing that has several inputs.

## View generated video

`-f lavfi` also works. You can see what picture a generating filter produces without making a file.

```console
$ ffplay -f lavfi testsrc2=size=640x360:rate=30
$ ffplay -f lavfi "sine=frequency=440" -nodisp
```

## Commonly used options

| Option | Meaning |
|---|---|
| `-ss 30` | Starts playing from the 30-second mark |
| `-t 10` | Plays for only 10 seconds |
| `-x 640`, `-y 360` | Sets the width and height of the window |
| `-fs` | Starts in full screen |
| `-an`, `-vn` | Does not play audio, or video |
| `-nodisp` | Does not open a window. Use it when you want to listen to audio only |
| `-loop 0` | Plays repeatedly |
| `-autoexit` | Exits when playback reaches the end |
| `-showmode waves` | Displays the audio waveform instead of video |

## Read from a pipe

If you pass the output of `ffmpeg` to `ffplay` through a pipe, you can see the result without making a file. This is handy when you want to try processing that uses `-filter_complex`.

```console
$ ffmpeg -v error -i input.mp4 -i logo.png -filter_complex "overlay=W-w-20:20" -f matroska - | ffplay -
```

If you make the output of `ffmpeg` `-`, it is written to standard output, and if you make the input of `ffplay` `-`, it reads from standard input. Standard output has no extension, so the format is specified with `-f matroska`.
