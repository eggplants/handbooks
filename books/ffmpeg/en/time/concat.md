# `concat`: join multiple files

A camera split a recording into files of a fixed size. Or you shot the first half and the second half separately and want one file. `ffmpeg` has several features named "concat", and which one you use depends on whether the files you are joining have matching formats.

- The formats match: the concat demuxer. It can join without re-encoding
- The formats differ: the `concat` filter. It joins with re-encoding

As an example, prepare two 5-second videos. They have the same resolution, frame rate, and codecs.

```console
$ ffmpeg -v error -f lavfi -i testsrc2=size=1280x720:rate=30 -f lavfi -i sine=frequency=440:sample_rate=48000 -t 5 -ac 2 part1.mp4
$ ffmpeg -v error -f lavfi -i smptebars=size=1280x720:rate=30 -f lavfi -i sine=frequency=880:sample_rate=48000 -t 5 -ac 2 part2.mp4
```

## The concat demuxer: join without re-encoding

Make a list that has one line for each file to be joined, in the order of joining.

```console
$ printf "file 'part1.mp4'\nfile 'part2.mp4'\n" > list.txt
$ cat list.txt
file 'part1.mp4'
file 'part2.mp4'
```

Read this list as input with `-f concat`. To `ffmpeg`, the files written in the list look like a single long input.

```console
$ ffmpeg -v error -f concat -i list.txt -c copy joined.mp4
$ ffprobe -v error -show_entries format=duration -of csv=p=0 joined.mp4
10.021354
```

Because of `-c copy`, it finishes in an instant, without re-encoding. The file names in the list are interpreted as paths relative to the directory where the list is placed.

### `-safe 0`: write absolute paths

If you write absolute paths in the list, they are rejected by default.

```console
$ printf "file '/home/alice/videos/part1.mp4'\nfile '/home/alice/videos/part2.mp4'\n" > abs.txt
$ ffmpeg -v error -f concat -i abs.txt -c copy joined2.mp4
[in#0 @ 0x6269b3876c40] Unsafe file name '/home/alice/videos/part1.mp4'
[in#0 @ 0x6269b3876940] Error opening input: Operation not permitted
Error opening input file abs.txt.
Error opening input files: Operation not permitted
```

So that it can handle even a list that someone else gave you safely, the concat demuxer does not accept absolute paths or paths that contain `..`. If you made the list yourself, turn this check off with `-safe 0`. `-safe` is an input option, so write it before `-i`.

```console
$ ffmpeg -v error -f concat -safe 0 -i abs.txt -c copy joined2.mp4
$ ffprobe -v error -show_entries format=duration -of csv=p=0 joined2.mp4
10.021354
```

### When the formats do not match

The concat demuxer assumes that all files have the same codecs, the same resolution, and the same sample rate. If you join files that do not match, it does not stop and runs to the end.

```console
$ ffmpeg -v error -f lavfi -i smptebars=size=640x360:rate=25 -f lavfi -i sine=frequency=880:sample_rate=44100 -t 5 small.mp4
$ printf "file 'part1.mp4'\nfile 'small.mp4'\n" > mixed.txt
$ ffmpeg -v error -f concat -i mixed.txt -c copy broken.mp4
$ ffprobe -v error -show_entries format=duration:stream=codec_type,width,height -of csv=p=0 broken.mp4
video,1280,720
audio
9.208833
```

**No error appears, but the resulting file is broken.** Joining 5 seconds and 5 seconds does not give 10 seconds. The resolution is recorded as 1280×720, that of the first file, but the second half contains 640×360 packets copied as they are. Change `-v error` to `-v warning` and you will see a large number of warnings that timestamps are going backward. After joining with the concat demuxer, check that the length matches the total.

## The `concat` filter: join files of different formats

Files of different formats have to be decoded, joined, and encoded again. Use the `concat` filter for this.

```console
$ ffmpeg -v error -i part1.mp4 -i small.mp4 -filter_complex "[1:v]scale=1280:720,fps=30[v1];[0:v][0:a][v1][1:a]concat=n=2:v=1:a=1[v][a]" -map "[v]" -map "[a]" joined3.mp4
$ ffprobe -v error -show_entries format=duration:stream=codec_type,width,height -of csv=p=0 joined3.mp4
video,1280,720
audio
10.000000
```

The contents of `-filter_complex` consist of two parts separated by `;`.

1. `[1:v]scale=1280:720,fps=30[v1]`: converts the video of the second file to the same resolution and frame rate as the first, and gives it the name `v1`.
2. `[0:v][0:a][v1][1:a]concat=n=2:v=1:a=1[v][a]`: passes in the video and audio of the first file and then the video and audio of the second, joins them, and names the results `v` and `a`.

In the options of `concat`, `n` is the number of files to join, and `v` and `a` are the numbers of video and audio streams per file. Line up the inputs in the order "first file's video, first file's audio, second file's video, second file's audio". The final `-map "[v]" -map "[a]"` puts the named results into the output. This notation is explained in detail in [`-filter_complex`: connect multiple inputs and outputs](../filters/complex.md).

The `concat` filter also requires the video resolutions to match. If you do not match them first with `scale`, it stops with an error. `ffmpeg` converts differences in audio sample rate automatically.
