# Extracting information

yt-dlp is a download tool, but the information it gathers before downloading is useful in its own right. You may want to know the length of a video. You may want a list of the titles in a playlist. You may want a script to receive the path of the finished file. For these uses, you do not pick values out of the log scrolling past; you have yt-dlp output only the values you want, in a fixed form.

The core of this is `-O` (`--print`).

## `-O` / `--print`: show fields

If you pass a field name to `-O`, only that value is shown.

```console
$ yt-dlp --print title --print '%(duration_string)s %(resolution)s %(filesize_approx)D' 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
Caminandes 3: Llamigos
2:30 1920x1080 26M
```

If the value is just a field name, that field is shown. If it contains `%(...)s`, it is treated as an output template. All the formatting explained in [`-o`: name files with an output template](../output/template.md) is available. Unlike file names, no characters are replaced, so the `:` in the title comes out as it is.

With `-O`, yt-dlp behaves differently from usual in two ways.

- It stops showing the log (the same as `--quiet`). Only the values you specify go to standard output.
- It stops downloading (the same as `--simulate`).

If you also want to download, add `--no-simulate`.

You can write `-O` more than once, and the values are shown one per line in the order you wrote them. There are also fields that exist only for `--print` and not in output templates.

| Field | Meaning |
|---|---|
| `filename` | The file name determined by the output template |
| `urls` | The URLs of the data of the selected formats, one line per format |
| `formats_table` | The same table as `-F` |
| `subtitles_table` | A table of the subtitles that people added |
| `automatic_captions_table` | A table of the automatically generated subtitles |
| `thumbnails_table` | The same table as `--list-thumbnails` |

You can pass the URLs you get from `urls` to other players or downloaders. A YouTube URL, however, expires after a few hours and can be used only from the same IP address it was obtained from.

## Choose when to print

If you put `WHEN:` at the start of the `-O` value, you choose at which stage of processing the value is shown. The later the stage, the more fields are available.

![Each stage from extraction to file placement has a name, and you can print or run something at that stage](../images/when-stages.svg)

| Stage | When |
|---|---|
| `pre_process` | Right after extraction |
| `after_filter` | After passing conditions such as `--match-filters` |
| `video` | After the formats are selected. The default for `--print` |
| `before_dl` | Just before the download |
| `post_process` | After the download |
| `after_move` | After the file is moved to its final location |
| `after_video` | After all the formats of one video have been processed |
| `playlist` | At the end of a playlist |

If you specify a stage after `before_dl`, yt-dlp downloads the video. Otherwise it would never reach that stage.

```console
$ yt-dlp -f 18 --print before_dl:'start %(id)s' --print after_move:filepath 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
start SkVqJ1SGeL0
/home/alice/Videos/Caminandes 3： Llamigos [SkVqJ1SGeL0].mp4
```

`filepath` is the absolute path where the file was placed, and it can be used only at `post_process` and `after_move`. It holds the real name, after post-processing has changed the extension. Use it when a script needs to receive the location of the file.

At the `playlist` stage, the fields are information about the playlist itself.

```console
$ yt-dlp --flat-playlist -I 1:2 -O '%(title)s' -O 'playlist:%(title)s (%(playlist_count)s)' 'https://www.youtube.com/playlist?list=PLav47HAVZMjnTFVZL-aImCQIC0uLZtNCz'
OVERGROWN - Blender Feature Film (Teaser)
SINGULARITY - Painterly Space Adventure
Blender Open Movies (18)
```

The same stage names are used by `--exec`, `--parse-metadata`, `--replace-in-metadata`, and `--print-to-file`.

## `--print-to-file`: write to a file

`--print-to-file` takes two arguments, a template and a file name, and appends the result to the file. The file name can also be an output template, so you can write to a different file for each video. [`--flat-playlist` / `-a`: get only the list, pass URLs in bulk](../playlist/flat.md) has an example of its use.

**`\t` and `\n` in a template are not converted to a tab or a newline.** To use a tab as a separator, pass a real tab character with a shell feature (`$'\t'` in bash or zsh).

## Change the progress display

You can change the progress line shown during a download with a template too. Pass `--progress-template` a template that uses the two dictionaries `progress` and `info`.

```console
$ yt-dlp --progress-template '%(info.id)s %(progress._percent_str)s %(progress._eta_str)s' URL
```

If another program calls yt-dlp and reads the progress, add `--newline`. The progress is then printed one line at a time instead of being overwritten, so it can be read line by line. If you do not need the progress, turn it off with `--no-progress`.
