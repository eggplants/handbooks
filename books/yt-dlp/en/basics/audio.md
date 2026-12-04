# `-x` / `-t`: extract only the audio

Some videos, such as lectures and music, do not need the picture. You could pick an audio-only format with `-f`, but an audio file with the extension `webm` can be awkward to handle in a music player. `-x` downloads the audio and then goes on to convert it to a common audio file format.

## `-x`: make an audio file

With `-x` (`--extract-audio`), yt-dlp selects the best audio format, downloads it, and converts it to an audio file with ffmpeg.

```console
$ yt-dlp -x 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
...
[info] SkVqJ1SGeL0: Downloading 1 format(s): 251
[download] Destination: Caminandes 3： Llamigos [SkVqJ1SGeL0].webm
[download] 100% of    2.36MiB in 00:00:00 at 9.54MiB/s
[ExtractAudio] Destination: Caminandes 3： Llamigos [SkVqJ1SGeL0].opus
Deleting original file Caminandes 3： Llamigos [SkVqJ1SGeL0].webm (pass -k to keep)
$ ls
Caminandes 3： Llamigos [SkVqJ1SGeL0].opus
```

The format selected is the audio-only `251`, and no video was downloaded. `251` is data in the Opus audio codec packed in `webm`, so the `[ExtractAudio]` step re-wraps the contents into an `.opus` file. The audio data is not re-created in the process, so the sound quality does not change.

On sites with no audio-only format, yt-dlp downloads a format that has video and audio together and extracts the audio from it. `-x` requires ffmpeg and ffprobe.

## `--audio-format`: specify the format

`--audio-format` specifies the format of the resulting file.

```console
$ yt-dlp -x --audio-format mp3 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
...
[info] SkVqJ1SGeL0: Downloading 1 format(s): 251
[download] Destination: Caminandes 3： Llamigos [SkVqJ1SGeL0].webm
[download] 100% of    2.36MiB in 00:00:00 at 12.27MiB/s
[ExtractAudio] Destination: Caminandes 3： Llamigos [SkVqJ1SGeL0].mp3
Deleting original file Caminandes 3： Llamigos [SkVqJ1SGeL0].webm (pass -k to keep)
```

The values you can specify are `best` (the default), `aac`, `alac`, `flac`, `m4a`, `mp3`, `opus`, `vorbis`, and `wav`. `best` keeps the original codec.

**If you specify a codec different from the original, the audio is compressed again.** The example above converts Opus to MP3. Each recompression lowers the quality a little, so specifying `flac` or `wav` does not make the sound better than the original. Unless you want MP3 because of the device you play it on, you should not add `--audio-format`.

`--audio-quality` sets the quality of the conversion. Pass a number from `0` (best) to `10` (worst), or a bitrate such as `128K`. The default is `5`.

## `-t`: use a preset

Frequently used sets of options come with names. Pass such a name to `-t` (`--preset-alias`).

```console
$ yt-dlp -t mp3 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
...
[ExtractAudio] Destination: Caminandes 3： Llamigos [SkVqJ1SGeL0].mp3
Deleting original file Caminandes 3： Llamigos [SkVqJ1SGeL0].webm (pass -k to keep)
```

`-t mp3` selects an MP3 audio format if there is one, and otherwise selects the best audio and converts it to MP3. There are five presets.

| Preset | Effect |
|---|---|
| `-t mp3` | Makes the audio MP3 |
| `-t aac` | Makes the audio AAC |
| `-t mp4` | Prefers H.264 and AAC and makes an `mp4` file |
| `-t mkv` | Makes an `mkv` file |
| `-t sleep` | Adds a wait between requests and downloads |

[`--alias` / `-t`: name a set of options](../config/alias.md) lists the options each one expands to. When you want a video file that plays on any device, `-t mp4` is the easy way.
