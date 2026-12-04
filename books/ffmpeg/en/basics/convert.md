# `ffmpeg -i`: convert formats

A video you received will not open in your player. Or you need to convert one to a format your editing software can read. Converting formats is the most basic use of `ffmpeg`, and you do it just by listing the input and output file names.

```console
$ ffmpeg -v error -i input.mp4 output.mkv
$ ls -sh
total 7.5M
3.9M input.mp4
3.6M output.mkv
```

Write the input after `-i` and the output last. There is no option that specifies the output format. `ffmpeg` looks at the extension of the output, `.mkv`, and decides on Matroska as the container.

## What it was converted to

The extension decided the container. What happened to the video and audio inside? Comparing the input and the output with `ffprobe` shows it. The following form prints the codec name and type of each stream, one line per stream.

```console
$ ffprobe -v error -show_entries stream=codec_type,codec_name -of csv=p=0 input.mp4
h264,video
aac,audio
$ ffprobe -v error -show_entries stream=codec_type,codec_name -of csv=p=0 output.mkv
h264,video
vorbis,audio
```

The video is still H.264, but the audio has changed from AAC to Vorbis. Because no codec was specified, `ffmpeg` used the default encoders that are set for each output container. The defaults for Matroska are H.264 for video and Vorbis for audio.

**Even though the video codec is the same H.264, the video has been re-encoded.** Unless you say otherwise, `ffmpeg` decodes every stream and re-encodes it. Re-encoding takes time and lowers the picture quality slightly. To avoid re-encoding when you do not need to change the codec, see [`-c copy`: repackage without re-encoding](copy.md).

## `-c:v` / `-c:a`: choose codecs

To choose the codec yourself instead of leaving it to the default, use `-c`. `-c:v` sets the video encoder and `-c:a` sets the audio encoder.

```console
$ ffmpeg -v error -i input.mp4 -c:v libx265 -c:a libopus output2.mkv
$ ffprobe -v error -show_entries stream=codec_type,codec_name -of csv=p=0 output2.mkv
hevc,video
opus,audio
$ ls -sh
total 9.9M
3.9M input.mp4
3.6M output.mkv
2.4M output2.mkv
```

`libx265` is an encoder for H.265 (HEVC), and `libopus` is an encoder for Opus. `ffprobe` prints the codec name, so the output reads `hevc` and `opus`. Encoder names and codec names differ because one codec can have several encoders.

`-c:v` and `-c:a` are output options, so write them before the output file name. An option written after the output applies to no file.

## Make an audio-only file

If the output is an audio format, the video is dropped automatically.

```console
$ ffmpeg -v error -i input.mp4 output.mp3
$ ffprobe -v error -show_entries stream=codec_type,codec_name -of csv=p=0 output.mp3
mp3,audio
```

MP3 is a container that cannot hold video, so `ffmpeg` selected only the audio stream. The rules for which streams are selected, and how to choose them yourself, are collected in [`-map`: choose the streams for the output](../cli/map.md).

## `-y` / `-n`: when the output already exists

If a file with the same name as the output already exists, `ffmpeg` asks whether it may overwrite it.

```console
$ ffmpeg -v error -i input.mp4 output.mkv
File 'output.mkv' already exists. Overwrite? [y/N]
```

Answer `y` and it overwrites the file; any other answer ends the run without doing anything. A script cannot answer the question, so decide in advance. `-y` overwrites without asking, and `-n` exits without asking.

```console
$ ffmpeg -v error -n -i input.mp4 output.mkv
File 'output.mkv' already exists. Exiting.
Error opening output file output.mkv.
Error opening output files: File exists
$ ffmpeg -v error -y -i input.mp4 output.mkv
```

**You cannot give the output the same file name as the input.** `ffmpeg` writes the output while it reads the input, so naming the same file stops it with an error.

```console
$ ffmpeg -v error -y -i input.mp4 input.mp4
Output input.mp4 same as Input #0 - exiting
Error opening output file input.mp4.
Error opening output files: Invalid argument
```

To replace the original file with the converted result, write it under another name and then `mv` it.

## When the extension does not determine the format

If you give the output an extension that `ffmpeg` does not know, it cannot decide on a container and stops.

```console
$ ffmpeg -v error -i input.mp4 output.xyz
[AVFormatContext @ 0x5fff321ebac0] Unable to choose an output format for 'output.xyz'; use a standard extension for the filename or specify the format manually.
[out#0 @ 0x5fff321c0d80] Error initializing the muxer for output.xyz: Invalid argument
Error opening output file output.xyz.
Error opening output files: Invalid argument
```

In that case, specify the container with `-f`. Write `-f matroska output.xyz` and it writes Matroska regardless of the extension. `-f` is also needed when you send the output to standard output or into a pipe. You can list the names you can specify with `ffmpeg -formats`.
