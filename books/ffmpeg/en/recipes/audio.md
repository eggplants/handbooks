# Extract and replace audio

You want to extract only the audio from a video of a talk, to listen to on your commute. You want to replace the audio with narration you recorded again later. Neither touches the video, so no video re-encoding is needed.

## Extract the audio

First, check the codecs of the audio inside.

```console
$ ffprobe -v error -select_streams a -show_entries stream=index,codec_name:stream_tags=language -of csv=p=0 movie.mkv
1,aac,jpn
2,aac,eng
```

It is AAC, so it can be copied into `.m4a` as it is. `-vn` leaves out the video, and `-c:a copy` copies the audio over without re-encoding.

```console
$ ffmpeg -v error -i movie.mkv -vn -sn -map 0:a:0 -c:a copy japanese.m4a
$ ffprobe -v error -show_entries stream=codec_name:format=duration -of default=nw=1 japanese.m4a
codec_name=aac
duration=10.001000
```

There are several audio streams, so `-map 0:a:0` selected the first. Because it is a copy, it finishes in an instant and the sound quality does not suffer.

For each codec, there is a fixed set of extensions it can be copied into.

| Audio codec | Extension |
|---|---|
| `aac` | `.m4a` |
| `mp3` | `.mp3` |
| `opus` | `.opus`, `.ogg` |
| `vorbis` | `.ogg` |
| `flac` | `.flac` |
| Any | `.mka` (Matroska) |

If the recipient wants MP3, you cannot copy, so re-encode.

```console
$ ffmpeg -v error -i movie.mkv -vn -map 0:a:0 -c:a libmp3lame -q:a 2 japanese.mp3
```

## Remove the audio

To simply remove the audio, add `-an` and copy the video.

```console
$ ffmpeg -v error -i input.mp4 -an -c:v copy mute.mp4
$ ffprobe -v error -show_entries stream=codec_type -of csv=p=0 mute.mp4
video
```

## Replace the audio

Take the video from the video file and the audio from another file. Use `-map` to specify what to use from which input.

```console
$ ffmpeg -v error -f lavfi -i sine=frequency=220:sample_rate=48000:duration=8 narration.wav
$ ffmpeg -v error -i input.mp4 -i narration.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 128k replaced.mp4
$ ffprobe -v error -show_entries stream=codec_type,duration -of csv=p=0 replaced.mp4
video,10.000000
audio,8.000000
```

The video is 10 seconds and the audio is 8 seconds. Even when the lengths differ, each goes in at its own length. The last 2 seconds are silent.

To cut to the shorter one, add `-shortest`.

```console
$ ffmpeg -v error -i input.mp4 -i narration.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 128k -shortest trimmed.mp4
$ ffprobe -v error -show_entries format=duration -of default=nw=1 trimmed.mp4
duration=8.000000
```

## Mix background music into the original audio

To mix another sound into the original audio instead of replacing it, use the `amix` filter. Lower the volume of the background music before mixing.

```console
$ ffmpeg -v error -i input.mp4 -i narration.wav -filter_complex "[1:a]volume=0.3[bgm];[0:a][bgm]amix=inputs=2:duration=first[a]" -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 128k mixed.mp4
$ ffprobe -v error -show_entries stream=codec_type,duration -of csv=p=0 mixed.mp4
video,10.000000
audio,10.000000
```

`volume=0.3` makes the background music 30 percent of its original level. `duration=first` of `amix` ends the output when the first input, the original audio, ends. By default, the output continues to match the longest input.

## Add audio per language

You can also keep the original audio and add audio in another language as a second stream.

```console
$ ffmpeg -v error -i input.mp4 -i narration.wav -map 0 -map 1:a -c:v copy -c:a:0 copy -c:a:1 aac -metadata:s:a:0 language=jpn -metadata:s:a:1 language=eng dual.mp4
$ ffprobe -v error -show_entries stream=index,codec_type:stream_tags=language -of csv=p=0 dual.mp4
0,video,und
1,audio,jpn
2,audio,eng
```

`-map 0` selected all the original streams, and `-map 1:a` selected the audio to add. The original audio is copied with `-c:a:0 copy`, and only the added audio is encoded, with `-c:a:1 aac`.
