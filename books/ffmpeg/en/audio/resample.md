# `-ar` / `-ac`: change the sample rate and channel count

A recording to be fed to speech recognition may be specified as "16000 Hz, mono". An old car navigation system reads only 44100 Hz MP3 files. There are many occasions to change the sample rate and channel count to suit the receiving side.

`-ar` is the sample rate and `-ac` is the channel count.

```console
$ ffmpeg -v error -i audio.wav -ar 16000 -ac 1 speech.wav
$ ffprobe -v error -show_entries stream=sample_rate,channels,bit_rate -of default=nw=1 speech.wav
sample_rate=16000
channels=1
bit_rate=256000
$ ls -sh audio.wav speech.wav
1.9M audio.wav
316K speech.wav
```

The sample rate became one third and the channels one half, so the size became one sixth.

## When going from stereo to mono

`-ac 1` mixes the left and right channels into one. If the same sound is in both channels, the volume stays the same as the original, and a sound that is in only one channel becomes half as loud.

To extract only one channel, or to set the mixing ratio yourself, use the `pan` filter. The following example makes mono from the left channel only.

```console
$ ffmpeg -v error -i audio.wav -af "pan=mono|c0=c0" left.wav
$ ffprobe -v error -show_entries stream=channels -of default=nw=1 left.wav
channels=1
```

`pan=mono|c0=c0` means "the output is mono, and its channel 0 is channel 0 of the input". Write `c0=0.5*c0+0.5*c1` and it mixes left and right half and half. `|` is a character that the shell interprets, so put the whole thing in quotes.

## When going from mono to stereo

If you specify `-ac 2` for a mono input, the same sound goes into both left and right. This is what the `-ac 2` did when `input.mp4` was made in [Basic usage](../basics/README.md): it turned a mono sine wave into stereo.

## Change the sample format

How many bits are used to record one sample is decided in WAV by the name of the PCM codec. `pcm_s16le` is 16 bits and `pcm_s24le` is 24 bits.

```console
$ ffmpeg -v error -i audio.wav -c:a pcm_s24le -ar 96000 hires.wav
$ ffprobe -v error -show_entries stream=codec_name,sample_rate,bits_per_raw_sample -of default=nw=1 hires.wav
codec_name=pcm_s24le
sample_rate=96000
bits_per_raw_sample=24
```

Raising the sample rate or the bit depth does not add information that the original recording lacks. Converting a 16-bit recording to 24 bits does not improve the sound; it only makes the file larger. Raise them only when the receiving side specifies the format.
