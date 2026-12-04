# Convert all the videos in a directory

A directory holds a few dozen `.mov` files imported from a camera. You want to convert them all to MP4 with the same settings. `ffmpeg` is a command that performs one conversion per run, so to process several files you call it repeatedly from a shell loop.

As an example, prepare three videos in `src`. The file names contain spaces.

```console
$ mkdir src out
$ for n in 1 2 3; do ffmpeg -v error -f lavfi -i testsrc2=size=640x360:rate=30 -f lavfi -i sine=frequency=${n}00 -t 2 "src/clip $n.mov"; done
$ ls src
clip 1.mov
clip 2.mov
clip 3.mov
```

## Loop with `for`

```console
$ for f in src/*.mov; do ffmpeg -v error -nostdin -i "$f" -c:v libx264 -crf 23 -c:a aac "out/$(basename "${f%.*}").mp4"; done
$ ls out
clip 1.mp4
clip 2.mp4
clip 3.mp4
```

Here is what each part of the loop does.

| Part | Meaning |
|---|---|
| `for f in src/*.mov` | Puts each `.mov` in `src` into `f`, one at a time |
| `"$f"` | The file name. It is enclosed in quotes so that it may contain spaces |
| `${f%.*}` | `f` with the last extension removed |
| `basename` | Removes the directory part |
| `-nostdin` | Stops `ffmpeg` from reading standard input |

`src/clip 1.mov` becomes `src/clip 1` through `${f%.*}` and `clip 1` through `basename`, and the output is `out/clip 1.mp4`.

## Why add `-nostdin`

A `for` loop works without `-nostdin`. It becomes necessary in a loop that reads a list of files from standard input. A problem arises when you write the list in a file and read it one line at a time with `while read`.

```console
$ rm out/*
$ ls src/*.mov > list.txt
$ while read -r f; do echo "converting: $f"; ffmpeg -v error -i "$f" -c:v libx264 -preset slow -vf scale=1280:-2 "out/$(basename "${f%.*}").mp4"; done < list.txt
converting: src/clip 1.mov
converting: rc/clip 2.mov
[in#0 @ 0x5b2b117669c0] Error opening input: No such file or directory
Error opening input file rc/clip 2.mov.
Error opening input files: No such file or directory
converting: src/clip 3.mov
$ ls out
clip 1.mp4
clip 3.mp4
```

**The second file name has lost its first character.** `ffmpeg` reads standard input so that it can accept key presses while it runs. The standard input of the loop is connected to `list.txt`, so `ffmpeg` read one character, the `s` of the next line, and `read` was handed `rc/clip 2.mov`.

With `-nostdin`, `ffmpeg` does not touch standard input.

```console
$ rm -f out/*
$ while read -r f; do echo "converting: $f"; ffmpeg -v error -nostdin -i "$f" -c:v libx264 -preset slow -vf scale=1280:-2 "out/$(basename "${f%.*}").mp4"; done < list.txt
converting: src/clip 1.mov
converting: src/clip 2.mov
converting: src/clip 3.mov
$ ls out
clip 1.mp4
clip 2.mp4
clip 3.mp4
```

When you call `ffmpeg` from a script, it is a good idea to always add `-nostdin`, whatever the shape of the loop.

## Skip files already converted

If you stop partway and run again, you are asked whether to overwrite even files that have already been converted. With `-nostdin` it cannot be answered, so that file is treated as a failure. Arrange for the loop to skip a file whose output already exists.

```console
$ rm "out/clip 2.mp4"
$ for f in src/*.mov; do o="out/$(basename "${f%.*}").mp4"; if [ -e "$o" ]; then echo "skipping: $o"; continue; fi; echo "converting: $f"; ffmpeg -v error -nostdin -i "$f" -c:v libx264 -crf 23 -c:a aac "$o"; done
skipping: out/clip 1.mp4
converting: src/clip 2.mov
skipping: out/clip 3.mp4
```

The `-n` option of `ffmpeg` also ends without overwriting when the output exists. However, `-n` gives a nonzero exit code, so it cannot be told apart from a failure. Checking on the shell side is easier to handle.

**A conversion that was stopped partway leaves a broken output behind.** The existence of an output file does not mean that the conversion finished. To be sure, write to a temporary name and rename it to the real name only when the conversion succeeds.

```console
$ rm out/*
$ for f in src/*.mov; do o="out/$(basename "${f%.*}").mp4"; [ -e "$o" ] && continue; ffmpeg -v error -nostdin -y -i "$f" -c:v libx264 -crf 23 -c:a aac "$o.part.mp4" && mv "$o.part.mp4" "$o"; done
$ ls out
clip 1.mp4
clip 2.mp4
clip 3.mp4
```

`&&` runs `mv` only when `ffmpeg` succeeds. The temporary name ends in `.mp4` because `ffmpeg` decides the output format from the extension.

## Convert only the files that match a condition

When you want to convert only videos that are not H.264, or shrink only the 4K ones, check with `ffprobe` and then branch. As an example, add one H.265 video.

```console
$ ffmpeg -v error -i input.mp4 -c:v libx265 -t 1 "src/clip 4.mov"
$ for f in src/*.mov; do c=$(ffprobe -v error -select_streams v:0 -show_entries stream=codec_name -of default=nw=1:nk=1 "$f"); echo "$c: $f"; done
h264: src/clip 1.mov
h264: src/clip 2.mov
h264: src/clip 3.mov
hevc: src/clip 4.mov
```

Convert only those whose codec is not `h264`, and handle the `h264` ones by copying.

```console
$ rm out/*
$ for f in src/*.mov; do o="out/$(basename "${f%.*}").mp4"; c=$(ffprobe -v error -select_streams v:0 -show_entries stream=codec_name -of default=nw=1:nk=1 "$f"); if [ "$c" = h264 ]; then ffmpeg -v error -nostdin -i "$f" -c copy "$o"; else ffmpeg -v error -nostdin -i "$f" -c:v libx264 -crf 23 -c:a copy "$o"; fi; done
$ for f in out/*.mp4; do echo "$(ffprobe -v error -select_streams v:0 -show_entries stream=codec_name -of default=nw=1:nk=1 "$f"): $f"; done
h264: out/clip 1.mp4
h264: out/clip 2.mp4
h264: out/clip 3.mp4
h264: out/clip 4.mp4
```

## Search subdirectories

To search inside subdirectories as well, use `find`. So that nothing breaks even if file names contain spaces or newlines, combine `-print0` with `read -d ''`.

```console
$ find src -name '*.mov' -print0 | while IFS= read -r -d '' f; do echo "$f"; done
src/clip 4.mov
src/clip 3.mov
src/clip 2.mov
src/clip 1.mov
```

This loop also reads from standard input, so `-nostdin` is essential when you call `ffmpeg` inside it.

## Run in parallel

libx264 uses several CPU cores in a single conversion, so running many at once does not speed things up much. When there are many small videos, or for processing that does not use up the cores, such as stream copy, running in parallel makes it faster. Specify the number to run at once with `-P` of `xargs`.

```console
$ rm out/*
$ find src -name '*.mov' -print0 | xargs -0 -P 4 -I{} sh -c 'ffmpeg -v error -nostdin -i "$1" -c:v libx264 -crf 23 -c:a aac "out/$(basename "${1%.*}").mp4"' _ {}
$ ls out
clip 1.mp4
clip 2.mp4
clip 3.mp4
clip 4.mp4
```

`xargs` passes the file names one at a time to `sh -c`, and `ffmpeg` is called inside it. The file name is received as `$1`. With `-P 4`, up to four run at the same time.
