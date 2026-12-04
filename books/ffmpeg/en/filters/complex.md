# `-filter_complex`: connect multiple inputs and outputs

You place two videos side by side. You make two files of different sizes from one video at the same time. `-vf` can be used only when there is one input and one output, so you cannot write such processing with it. `-filter_complex` lets you attach labels to the inputs and outputs of filters and connect them freely.

## Connect with labels

Inside `-filter_complex`, write the label of the input before a filter and the label of the output after it, in the form `[name]`.

```text
[0:v]scale=640:-2[small]
```

Read this as "take the video of input 0, shrink it, and name the result `small`". The input label `[0:v]` uses the same "input number:stream specifier" notation as `-map`. You can give the output label any name you like.

You put the named result into the output file with `-map`.

```console
$ ffmpeg -v error -i input.mp4 -filter_complex "[0:v]scale=640:-2[small]" -map "[small]" -map 0:a -c:a copy small.mp4
$ ffprobe -v error -show_entries stream=codec_type,width -of csv=p=0 small.mp4
video,640
audio
```

`-map "[small]"` selects the result of the filter, and `-map 0:a` selects the audio of the input. Audio that has not passed through a filter can be copied with `-c:a copy`.

**An output you have named must always be used somewhere.** If you forget to write `-map`, the command stops with an error.

```console
$ ffmpeg -v error -i input.mp4 -filter_complex "[0:v]scale=640:-2[small]" forgot.mp4
[fc#0 @ 0x5b49639e6980] Filter 'scale:default' has output 0 (small) unconnected
Error binding filtergraph inputs/outputs: Invalid argument
```

If you do not write an output label, the result goes automatically into the first output file. With one input and one output, you can omit the labels and write it the same way as `-vf`.

## Write several chains separated by `;`

A run of filters joined with `,` is called a chain. In `-filter_complex` you can write several chains separated by `;`. If you write the output label of one chain as the input label of another, the two are connected.

The following example uses `split` to divide the video into two, shrinks each to a different size, and writes them out to two files.

```console
$ ffmpeg -v error -i input.mp4 -filter_complex "[0:v]split[a][b];[a]scale=640:-2[small];[b]scale=320:-2[tiny]" -map "[small]" -map 0:a small2.mp4 -map "[tiny]" -map 0:a tiny.mp4
$ ffprobe -v error -select_streams v:0 -show_entries stream=width,height -of csv=p=0 small2.mp4
640,360
$ ffprobe -v error -select_streams v:0 -show_entries stream=width,height -of csv=p=0 tiny.mp4
320,180
```

The three chains are connected as follows.

1. `[0:v]split[a][b]`: duplicates the video of the input into `a` and `b`.
2. `[a]scale=640:-2[small]`: shrinks `a` to a width of 640 and makes it `small`.
3. `[b]scale=320:-2[tiny]`: shrinks `b` to a width of 320 and makes it `tiny`.

A label can be used as an input only once. When you want to use the same video in two places, divide it with `split`, as in this example. The filter that divides audio is `asplit`.

`-map` is an output option, so which output file a stream goes to is decided by which file name the option is written before. `-map "[small]" -map 0:a` applies to `small2.mp4`, and `-map "[tiny]" -map 0:a` applies to `tiny.mp4`. The input is decoded only once, so this is faster than running the same command twice.

## Combine multiple inputs

For a filter that takes several inputs, write the input labels side by side. Take `amix`, which mixes audio, as an example. It mixes the two audio streams of `movie.mkv` into one.

```console
$ ffmpeg -v error -i movie.mkv -filter_complex "[0:a:0][0:a:1]amix=inputs=2[mixed]" -map 0:v -map "[mixed]" -c:v copy mixed.mp4
$ ffprobe -v error -show_entries stream=codec_type,codec_name -of csv=p=0 mixed.mp4
h264,video
aac,audio
```

`[0:a:0][0:a:1]` are the first and second audio streams of input 0. `amix` mixes them into one audio stream. No filter was applied to the video, so it was selected with `-map 0:v` and copied with `-c:v copy`.

`overlay`, which lays one video over another, is covered in [`overlay`: lay one video over another](overlay.md), and `hstack` and `xstack`, which arrange videos side by side, in [`hstack` / `xstack`: arrange videos side by side](../recipes/stack.md). `concat`, which joins, was explained in [`concat`: join multiple files](../time/concat.md).

## Write a long filtergraph in a file

When a filtergraph gets long, it is hard to read on the command line. If you put `/` before the name of an option, you can have its value read from a file.

```console
$ printf '[0:v]split[a][b];\n[a]scale=640:-2[small];\n[b]scale=320:-2[tiny]\n' > graph.txt
$ cat graph.txt
[0:v]split[a][b];
[a]scale=640:-2[small];
[b]scale=320:-2[tiny]
$ ffmpeg -v error -y -i input.mp4 -/filter_complex graph.txt -map "[small]" -map 0:a small2.mp4 -map "[tiny]" -map 0:a tiny.mp4
```

Newlines are allowed inside the file, so you can put each chain on its own line. Not having to think about shell quoting is another advantage.
