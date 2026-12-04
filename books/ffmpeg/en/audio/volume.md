# `volume` / `loudnorm`: even out the volume

The voices in a recorded meeting are quiet, and they are hard to hear even with the player's volume at maximum. You join several videos, and the volume changes at every switch. There are two filters that change volume: `volume`, which changes everything by a fixed factor, and `loudnorm`, which measures the perceived loudness and matches it to a target.

## Measure the current volume

Before changing anything, measure the current volume. The `volumedetect` filter reads the audio to the end and displays the mean and maximum volume. It only measures, so the output is discarded with `-f null -`.

```console
$ ffmpeg -hide_banner -i audio.wav -af volumedetect -f null - 2>&1 | grep -E "mean_volume|max_volume"
[Parsed_volumedetect_0 @ 0x72db40002400] mean_volume: -24.1 dB
[Parsed_volumedetect_0 @ 0x72db40002400] max_volume: -20.7 dB
```

The unit dB is a value that takes the largest level that can be recorded as 0, and the more negative the number, the quieter the sound. If `max_volume` is `-20.7 dB`, even the loudest moment has 20.7 dB of headroom to the maximum.

## `volume`: change by a fixed factor

Give `volume` a factor or a value in dB.

```console
$ ffmpeg -v error -i audio.wav -af volume=6dB louder.wav
$ ffmpeg -hide_banner -i louder.wav -af volumedetect -f null - 2>&1 | grep -E "mean_volume|max_volume"
[Parsed_volumedetect_0 @ 0x7c704c002400] mean_volume: -18.1 dB
[Parsed_volumedetect_0 @ 0x7c704c002400] max_volume: -14.7 dB
```

Both the mean and the maximum went up by exactly 6 dB. Writing it as a factor, `volume=2`, gives almost the same result. 6 dB corresponds to roughly a factor of 2.

**If you raise it too much, the sound distorts.** Whatever exceeds 0 dB in the maximum volume cannot be recorded and is clipped. If `max_volume` is `-20.7 dB`, you can raise the volume by up to 20.7 dB. Measure with `volumedetect` first, and specify a value slightly smaller than the absolute value of `max_volume`.

## `loudnorm`: match the perceived loudness to a target

Even when the maximum volume is the same, the perceived loudness is not. Of a recording with one brief loud sound and a recording that stays at the same level throughout, the latter sounds louder. In broadcasting and streaming, perceived loudness is measured in a unit called LUFS and matched from program to program. `loudnorm` matches the volume to a target using this way of measuring.

```console
$ ffmpeg -v error -i audio.wav -af loudnorm=I=-16:TP=-1.5:LRA=11 -ar 48000 normalized.wav
```

| Option | Default | Meaning |
|---|---|---|
| `I` | -24 | The target loudness (LUFS). For streaming, -16 to -14 is commonly used |
| `TP` | -2 | The upper limit on the maximum volume (dBTP) |
| `LRA` | 7 | The target for the difference between loud and quiet parts (LU) |

Measuring the result with the `ebur128` filter shows the target of -16 LUFS.

```console
$ ffmpeg -hide_banner -i normalized.wav -af ebur128 -f null - 2>&1 | grep -A2 "Integrated loudness"
  Integrated loudness:
    I:         -16.0 LUFS
    Threshold: -26.0 LUFS
```

**After `loudnorm`, the sample rate becomes 192000 Hz.** To measure the maximum volume accurately, `loudnorm` raises the sample rate internally. If you output it as it is, the file becomes four times as large. Return it to the original value with `-ar 48000`, as in the example above.

```console
$ ffmpeg -v error -i audio.wav -af loudnorm=I=-16:TP=-1.5:LRA=11 forgot.wav
$ ffprobe -v error -show_entries stream=sample_rate -of default=nw=1 forgot.wav
sample_rate=192000
$ ls -sh normalized.wav forgot.wav
7.4M forgot.wav
1.9M normalized.wav
```

## Change the volume of a video

When you apply it to the audio of a video, copy the video with `-c:v copy` and re-encode only the audio. A stream that has a filter applied cannot be copied, so you cannot write `-c:a copy`.

```console
$ ffmpeg -v error -i input.mp4 -c:v copy -af loudnorm=I=-16:TP=-1.5:LRA=11 -ar 48000 -c:a aac normalized.mp4
```

## Match accurately in two passes

If you apply `loudnorm` only once, it adjusts the volume little by little to suit the sound as it arrives, without knowing what is coming. The original dynamics can change; quiet scenes may be lifted, for example. If you measure the whole file beforehand and pass those values to a second run, it only has to move the whole recording by a fixed factor.

The first run only measures; have it display the result with `print_format=json`.

```console
$ ffmpeg -hide_banner -i audio.wav -af loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json -f null - 2>&1 | sed -n '/^{/,/^}/p'
{
	"input_i" : "-21.75",
	"input_tp" : "-20.72",
	"input_lra" : "0.00",
	"input_thresh" : "-31.75",
	"output_i" : "-16.04",
	"output_tp" : "-14.93",
	"output_lra" : "0.00",
	"output_thresh" : "-26.04",
	"normalization_type" : "dynamic",
	"target_offset" : "0.04"
}
```

Pass the values of `input_i`, `input_tp`, `input_lra`, `input_thresh`, and `target_offset` to the second run as `measured_I`, `measured_TP`, `measured_LRA`, `measured_thresh`, and `offset`. `linear=true` specifies the method that moves everything by a fixed factor.

```console
$ ffmpeg -v error -i audio.wav -af loudnorm=I=-16:TP=-1.5:LRA=11:measured_I=-21.75:measured_TP=-20.72:measured_LRA=0.00:measured_thresh=-31.75:offset=0.04:linear=true -ar 48000 normalized2.wav
$ ffmpeg -hide_banner -i normalized2.wav -af ebur128 -f null - 2>&1 | grep -A2 "Integrated loudness"
  Integrated loudness:
    I:         -16.0 LUFS
    Threshold: -26.0 LUFS
```
