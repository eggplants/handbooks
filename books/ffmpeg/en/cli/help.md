# `-codecs` / `-formats` / `-h`: find out which features are available

You wrote `-c:v libx265` exactly as an explanation said, but the command stops with `Unknown encoder 'libx265'`. Unless it is a typo, your `ffmpeg` was built without libx265 enabled. The features available in `ffmpeg` differ from build to build, so the reliable way to find out what you can use is to ask your own `ffmpeg`.

## `-codecs` / `-encoders` / `-decoders`: look up codecs

`-codecs` prints a list of the codecs it can read and write. It runs to more than 500 lines, so narrow it down with `grep`.

```console
$ ffmpeg -hide_banner -codecs | grep -E " (h264|hevc|av1|aac|opus) "
 DEV.LS av1                  Alliance for Open Media AV1 (decoders: libdav1d libaom-av1 av1) (encoders: libaom-av1 libsvtav1)
 DEV.LS h264                 H.264 / AVC / MPEG-4 AVC / MPEG-4 part 10 (decoders: h264 h264_v4l2m2m) (encoders: libx264 libx264rgb h264_v4l2m2m)
 DEV.LS hevc                 H.265 / HEVC (High Efficiency Video Coding) (decoders: hevc hevc_v4l2m2m) (encoders: libx265 hevc_v4l2m2m)
 DEA.L. aac                  AAC (Advanced Audio Coding) (decoders: aac aac_fixed)
 DEAIL. opus                 Opus (Opus Interactive Audio Codec) (decoders: opus libopus) (encoders: opus libopus)
```

The characters at the left edge show what can be done with that codec. The first character, `D`, means it can be decoded; the second, `E`, means it can be encoded; and the third is the type (`V` for video, `A` for audio, `S` for subtitles). The parentheses at the end of the line list the names of the available decoders and encoders. What you pass to `-c:v` is a name from inside these parentheses.

A line with no `encoders:` parentheses shows that there is exactly one encoder, with the same name as the codec. `aac` is such a case, and you write `-c:a aac`.

To see only encoders, use `-encoders`.

```console
$ ffmpeg -hide_banner -encoders | grep -E "264|aac"
 V....D libx264              libx264 H.264 / AVC / MPEG-4 AVC / MPEG-4 part 10 (codec h264)
 V....D libx264rgb           libx264 H.264 / AVC / MPEG-4 AVC / MPEG-4 part 10 RGB (codec h264)
 V..... h264_v4l2m2m         V4L2 mem2mem H.264 encoder wrapper (codec h264)
 A....D aac                  AAC (Advanced Audio Coding)
```

If there is no `libx264` line, that `ffmpeg` cannot encode H.264. You need to install a different build.

## `-formats` / `-muxers` / `-demuxers`: look up containers

`-formats` prints a list of the containers it can read and write. `D` means it can read and `E` means it can write.

```console
$ ffmpeg -hide_banner -formats | grep -E " (mp4|matroska|webm|mov,mp4.*) "
  E  matroska        Matroska
 D   mov,mp4,m4a,3gp,3g2,mj2 QuickTime / MOV
  E  mp4             MP4 (MPEG-4 Part 14)
  E  webm            WebM
```

The names that appear here are the names you pass to `-f`. Matroska has the extension `.mkv`, but you write `matroska` for `-f`.

## `-filters`: look up filters

```console
$ ffmpeg -hide_banner -filters | grep -E " (scale|overlay|volume) "
 T. volume            A->A       Change input volume.
 TS overlay           VV->V      Overlay a video source on top of the input.
 .. scale             V->V       Scale the input video size and/or convert the image format.
 .. showvolume        A->V       Convert input audio volume to video output.
```

The third column shows the types of input and output. `V->V` is a filter that takes one video stream and returns one video stream, and `A->A` is an audio filter. The `VV->V` of `overlay` means that it takes two video streams and combines them into one.

## `-h`: look up options

Each encoder and filter has its own options. Pass a type and a name to `-h` and it prints the list of those options.

```console
$ ffmpeg -hide_banner -h encoder=aac
Encoder aac [AAC (Advanced Audio Coding)]:
    General capabilities: dr1 delay small
    Threading capabilities: none
    Supported sample rates: 96000 88200 64000 48000 44100 32000 24000 22050 16000 12000 11025 8000 7350
    Supported sample formats: fltp
AAC encoder AVOptions:
  -aac_coder         <int>        E...A...... Coding algorithm (from 0 to 2) (default nmr)
     twoloop         0            E...A...... Two loop searching method
     fast            1            E...A...... Fast search
     nmr             2            E...A...... Noise-to-mask ratio scalefactor trellis
  -aac_ms            <boolean>    E...A...... Force M/S stereo coding (default auto)
  -aac_is            <boolean>    E...A...... Intensity stereo coding (default true)
  -aac_pns           <boolean>    E...A...... Perceptual noise substitution (default true)
  -aac_tns           <boolean>    E...A...... Temporal noise shaping (default true)
  -aac_pce           <boolean>    E...A...... Forces the use of PCEs (default false)
  -aac_rc            <int>        E...A...... Rate-control mode (NMR coder) (from 0 to 1) (default cbr)
     cbr             0            E...A...... Constant bitrate (corridor + leaky bucket)
     abr             1            E...A...... Average bitrate (constant-quality target, slow rate servo)
  -aac_nmr_speed     <int>        E...A...... NMR coder speed level: 0 = slowest/best, higher trades quality for speed (from 0 to 4) (default 0)
  -aac_allow_71wide  <boolean>    E...A...... Allow non-PCE use of 7.1(wide) channel layout (default false)


Exiting with exit code 0
```

It shows the sample rates the encoder accepts and the names, types, and default values of its options. The types you can specify are as follows.

| Written as | What is shown |
|---|---|
| `-h encoder=libx264` | The encoder's options and the pixel formats it accepts |
| `-h decoder=h264` | The decoder's options |
| `-h muxer=mp4` | The options of the container being written, and its default codecs |
| `-h demuxer=concat` | The options of the container being read |
| `-h filter=scale` | The filter's options |

`-h muxer=` can also be used to find out what is selected when you do not specify a codec.

```console
$ ffmpeg -hide_banner -h muxer=webm | head -6
Muxer webm [WebM]:
    Common extensions: webm.
    Mime type: video/webm.
    Default video codec: vp9.
    Default audio codec: opus.
    Default subtitle codec: webvtt.
```

The options of `ffmpeg` itself are shown by `-h` alone for the basic ones and by `-h long` for more. `-h full` includes the options of all encoders and containers, so it runs to more than 10,000 lines. It is better suited to saving in a file and searching.

## Other lists

| Option | What it lists |
|---|---|
| `-pix_fmts` | Pixel formats |
| `-sample_fmts` | Audio sample formats |
| `-layouts` | Channel layouts |
| `-colors` | Color names |
| `-hwaccels` | Hardware decoding methods |
| `-protocols` | Protocols that can be read and written |
| `-bsfs` | Bitstream filters |
