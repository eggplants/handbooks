# `aac` / `libopus` / `libmp3lame`: choose a codec and bitrate

The audio codec is decided by the container it goes into and by who will play it. Common pairings are AAC for MP4, Opus for WebM, and MP3 for audio-only files that you hand to anyone.

| Codec | Encoder | Main containers | Guideline bitrate for stereo |
|---|---|---|---|
| AAC | `aac` | MP4, M4A, Matroska | 128k to 192k |
| Opus | `libopus` | WebM, Ogg, Matroska, MP4 | 96k to 128k |
| MP3 | `libmp3lame` | MP3 | Around 192k, or `-q:a 2` |
| FLAC | `flac` | FLAC, Matroska | Not specified |

Specify the bitrate with `-b:a`.

```console
$ ffmpeg -v error -i audio.wav -c:a aac -b:a 192k music.m4a
$ ffmpeg -v error -i audio.wav -c:a libopus -b:a 96k music.opus
$ ffmpeg -v error -i audio.wav -c:a libmp3lame -b:a 192k music.mp3
$ ffmpeg -v error -i audio.wav -c:a flac music.flac
$ ls -sh audio.wav music.*
1.9M audio.wav
140K music.flac
236K music.m4a
236K music.mp3
132K music.opus
```

For formats where the output extension determines a single codec, you can omit `-c:a`. For `music.mp3`, libmp3lame is selected; for `music.flac`, FLAC; and for `music.opus`, libopus.

## `aac`: the AAC encoder built into FFmpeg

`aac` is an encoder that FFmpeg itself provides, and you can use it without any external library. If you do not specify `-b:a`, stereo gets 128 kilobits per second. This encoder was greatly improved in 9.1. Older explanations advise that "the built-in AAC encoder has low sound quality, so use another library", but that advice applies to older versions.

When in doubt about the audio for an MP4, choose AAC. Almost every device can play it.

## `libopus`: strong at low bitrates

Opus is said to give better sound quality than AAC or MP3 at the same bitrate, and it is widely used for voice calls and streaming at low bitrates.

Opus accepts only a limited set of sample rates. 44100 Hz cannot be used. If you pass a 44100 Hz input as it is, `ffmpeg` converts it to 48000 Hz automatically, so you do not usually need to worry about it. If you state `-ar 44100` explicitly, the encoder rejects it.

```console
$ ffmpeg -v error -i audio.wav -c:a libopus -ar 44100 bad.opus 2>&1 | head -7
[libopus @ 0x575c4bd58a80] Specified sample rate 44100 is not supported by the libopus encoder
[libopus @ 0x575c4bd58a80] Supported sample rates:
[libopus @ 0x575c4bd58a80]   48000
[libopus @ 0x575c4bd58a80]   24000
[libopus @ 0x575c4bd58a80]   16000
[libopus @ 0x575c4bd58a80]   12000
[libopus @ 0x575c4bd58a80]   8000
```

## `libmp3lame`: set quality with `-q:a`

For MP3 there are two methods: fixing the bitrate, and specifying a quality and letting the bitrate vary. `-b:a` is the former and `-q:a` is the latter. `-q:a` takes a value from 0 to 9, and the smaller the value, the higher the quality. 2 is commonly used.

```console
$ ffmpeg -v error -i audio.wav -c:a libmp3lame -q:a 2 vbr.mp3
$ ffprobe -v error -show_entries stream=codec_name,bit_rate -of default=nw=1 vbr.mp3
codec_name=mp3
bit_rate=48727
```

The audio in the example is a simple sine wave, so a very low bitrate suffices. With the method that specifies quality, the bitrate is determined by the complexity of the sound.

The meaning of `-q:a` differs from encoder to encoder. In libmp3lame a smaller value means higher quality, but in libvorbis a larger value does. Do not carry a value over to another codec.

## Leave the audio unchanged

If you do not need to touch the audio, copy it with `-c:a copy`. When you re-encode only the video, there is no reason to recompress the audio and degrade it as well.

```console
$ ffmpeg -v error -i input.mp4 -c:v libx264 -crf 28 -c:a copy smaller.mp4
```

You cannot copy the audio when the output container cannot hold that codec, and when you apply a filter such as a volume change.
