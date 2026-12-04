# `-b:v` / `-pass`: specify the bitrate

The upload destination has a limit of 25 megabytes. The bandwidth of the connection fixes how much data you can send per second. In cases like these, you want to decide the size first, not the quality. `-crf` is a method that holds quality, so you do not know the size until the encode is done. To fix the size, specify the bitrate.

`-b:v` specifies the target bitrate of the video. `1M` is 1 megabit per second, and `500k` is 500 kilobits per second.

```console
$ ffmpeg -v error -i input.mp4 -c:v libx264 -b:v 1M -an b1m.mp4
$ ffprobe -v error -show_entries format=bit_rate,size -of default=nw=1 b1m.mp4
size=1261109
bit_rate=1008887
```

At 1 megabit per second for 10 seconds, the total is 10 megabits, which is 1.25 megabytes. The result was 1.26 megabytes, almost exactly on target.

## Work backward from a target size

The size is determined by multiplying the bitrate by the length.

```text
size (bits) = (video bitrate + audio bitrate) × length (seconds)
```

To fit a 60-second video into 25 megabytes, divide 25 × 8 = 200 megabits by 60 seconds, which gives up to 3.3 megabits per second in total. If you allot 128 kilobits to the audio, the video gets 3.2 megabits per second. Leave some margin and specify around `-b:v 3M`.

## `-pass`: approach the target in two passes

In a single pass, the encoder distributes bits without knowing what scenes lie ahead. If it uses too many in the first half, it has no choice but to cut back in the second half, and in a long video the result can miss the target or vary in picture quality from scene to scene. To avoid this, encode in two passes. The first pass examines the whole video and logs how complex each scene is. The second pass distributes bits on the basis of that log.

```console
$ ffmpeg -v error -y -i input.mp4 -c:v libx264 -b:v 1M -pass 1 -an -f null /dev/null
$ ffmpeg -v error -i input.mp4 -c:v libx264 -b:v 1M -pass 2 -an twopass.mp4
$ ffprobe -v error -show_entries format=bit_rate,size -of default=nw=1 twopass.mp4
size=1248134
bit_rate=998507
```

The first pass only collects the log, so its output is thrown away. `-f null /dev/null` specifies an output that writes nothing. On Windows, write `NUL` instead of `/dev/null`. Use the same encoding settings, such as `-b:v`, in the first and second passes.

The log from the first pass is written to `ffmpeg2pass-0.log` and `ffmpeg2pass-0.log.mbtree` in the current directory.

```console
$ ls
b1m.mp4
ffmpeg2pass-0.log
ffmpeg2pass-0.log.mbtree
input.mp4
movie.mkv
subs.srt
twopass.mp4
```

**The log files are not deleted automatically.** Delete them yourself when you are done. If you run two 2-pass encodes in the same directory at the same time, they compete for the log files. In that case, change the prefix of the log file names with `-passlogfile`.

## `-maxrate` / `-bufsize`: set an upper limit while keeping quality

In streaming, what matters more than the average size is that "no moment exceeds the bandwidth of the connection". After setting the quality with `-crf`, you can specify the bitrate ceiling with `-maxrate`, and the length of the interval over which the ceiling is judged with `-bufsize`.

```console
$ ffmpeg -v error -i input.mp4 -c:v libx264 -crf 23 -maxrate 1M -bufsize 2M -an capped.mp4
$ ffprobe -v error -show_entries format=bit_rate -of default=nw=1 capped.mp4
bit_rate=1077034
```

Video that would run to about 3 megabits per second with `-crf 23` alone was held near the ceiling. `-bufsize` is often set to between 1 and 2 times `-maxrate`. The smaller it is, the more strictly the ceiling is observed, but the more easily picture quality drops in scenes with a lot of motion.

## Which one to use

| Goal | Setting |
|---|---|
| Fix the quality, and let the size fall where it may | `-crf` |
| Fix the size | `-b:v` and two passes |
| Fix the quality, but there is a ceiling on the instantaneous bitrate | `-crf` with `-maxrate` and `-bufsize` |

If you are only saving the file for yourself, `-crf` is enough. You need to specify a bitrate when a constraint is imposed from outside, on the size or on the connection.
