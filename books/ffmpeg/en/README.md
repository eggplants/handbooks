# Introduction

A video shot on a phone is too large to attach to an email. A screen recording saved as `.mov` has to reach someone who wants an `.mp4`. You want only the audio from a meeting recording. Anyone who works with video runs into jobs like these, where a file needs to change shape a little. You could look for a dedicated app each time, but every one of these jobs does the same thing inside: it reads a file, pulls out the video and audio, processes them if needed, and writes the result to another file.

FFmpeg is a tool that runs this procedure from the command line. To change only the format, you just list the input and output file names.

```console
$ ffmpeg -v error -i input.mp4 output.mkv
$ ls
input.mp4
output.mkv
```

Cutting, shrinking, joining, and burning in subtitles can be written the same way, by adding options to this one line. This book explains how to add them, one goal at a time.

![ffmpeg converts, ffprobe inspects, and ffplay plays](images/three-commands.svg)

Installing FFmpeg gives you three commands: `ffmpeg`, which converts; `ffprobe`, which inspects what is inside a file; and `ffplay`, which plays a file so you can check it. This book centers on `ffmpeg`, but it uses `ffprobe` from the start to check the contents before and after a conversion.

## Audience

This book is for readers who can run commands in a shell. It assumes no knowledge of video compression. Terms such as container and codec are explained where they first appear.

## Version

The explanations and examples in this book are based on FFmpeg 9.1, released on November 20, 2026. Check your version with `ffmpeg -version`.

Which encoders and filters are available depends on the external libraries that were enabled when FFmpeg was built. The examples in this book were run on Debian 13 with an `ffmpeg` built from source with libx264, libx265, libvpx, libsvtav1, libopus, libmp3lame, libass, and others enabled. To find out what your own `ffmpeg` includes, see [`-codecs` / `-formats` / `-h`: find out which features are available](cli/help.md).

## Conventions

Command lines start with `$` to set them apart from their output. The examples use the login name `alice` and the home directory `/home/alice`, and the example files are in `~/videos`.

Each time it runs, `ffmpeg` prints its version, details of the input and output, and encoder statistics. Most examples in this book add `-v error`, which shows only errors, to leave this output out. The next example cuts the first 3 seconds out of a 10-second video. If it finishes without printing anything, it succeeded.

```console
$ ffmpeg -v error -i input.mp4 -t 3 short.mp4
```

To learn how to read the output that is left out, see [`-hide_banner` / `-loglevel` / `-stats`: read the log and progress output](basics/log.md).

## Reading this book

The [Basic usage](basics/README.md) chapter in Part 1 teaches you to convert formats and check what is inside a file. That chapter also has `ffmpeg` itself create the video that the examples use.

Part 2 has one chapter for each thing you may want to do. Its first chapter, [Building a command line](cli/README.md), explains where to write options and is a prerequisite for the rest. You can look up the other chapters as you need them. Part 3 collects worked examples that combine the pieces from Part 2, and the appendix lists options and notation.
