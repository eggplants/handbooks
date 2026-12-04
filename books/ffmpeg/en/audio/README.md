# Encoding audio

You went through every video option and perfected the picture, but you specified nothing for the audio. This happens often. Audio is small compared with video, so leaving it at the defaults hardly affects the size. Even so, problems such as no sound on the recipient's device, or a meeting recording too quiet to hear, come from audio settings.

Three values characterize an audio stream.

- Sample rate: how many times per second the sound is recorded. 48000 Hz and 44100 Hz are commonly used
- Channel count: 1 is mono and 2 is stereo
- Bitrate: the amount of data per second. For a compressing codec, it determines the sound quality and the size

As the material for this chapter, extract the audio from `input.mp4` to an uncompressed WAV. `-vn` means "leave video out of the output".

```console
$ ffmpeg -v error -i input.mp4 -vn audio.wav
$ ffprobe -v error -show_entries stream=codec_name,sample_rate,channels,bit_rate -of default=nw=1 audio.wav
codec_name=pcm_s16le
sample_rate=48000
channels=2
bit_rate=1536000
$ ls -sh audio.wav
1.9M audio.wav
```

At 48000 Hz, 2 channels, and 16 bits per sample, the bitrate is 48000 × 2 × 16 = 1536000, which is about 1.5 megabits per second. For 10 seconds, that is 1.9 megabytes. A compressing codec reduces this to about a tenth.

Audio can be held in three ways, depending on whether it is compressed and whether the compression discards information.

| Type | Codecs | Use |
|---|---|---|
| Lossy | AAC, Opus, MP3, Vorbis | Distribution and streaming. The file gets small, but it cannot be restored to the original |
| Lossless | FLAC, ALAC | Archiving and editing material. It can be restored to the same sound as the original |
| Uncompressed | PCM (WAV) | In the middle of editing |

Repeated encoding with a lossy codec lowers the sound quality each time. Keep the audio as WAV or FLAC during editing, and convert it to a lossy codec just once, at the final stage of distribution.
