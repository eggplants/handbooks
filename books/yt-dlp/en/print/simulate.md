# `-s` / `--skip-download`: check without downloading

When you try a new option on a video of several GB or a playlist of hundreds of videos, waiting to see the result is painful. Whether the format specification is right, how many videos the filter leaves, what the file names will be: all of these are decided before the download. yt-dlp has two options that skip the download and run only part of the way. They stop at different points, so choose according to what you want to check.

| Option | Extraction | Format selection | Writing files | Video download |
|---|---|---|---|---|
| None | Yes | Yes | Yes | Yes |
| `--skip-download` | Yes | Yes | Yes | No |
| `-s`, `--simulate` | Yes | Yes | No | No |

## `-s`: check without writing anything

`-s` (`--simulate`) runs through extraction and format selection and writes nothing to disk.

```console
$ yt-dlp -s 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
[youtube] Extracting URL: https://www.youtube.com/watch?v=SkVqJ1SGeL0
[youtube] SkVqJ1SGeL0: Downloading webpage
[youtube] SkVqJ1SGeL0: Downloading tv samsung player API JSON
[youtube] SkVqJ1SGeL0: Downloading visionos player API JSON
[youtube] SkVqJ1SGeL0: Downloading player 21c1f4b5-tv
[youtube] [jsc:deno] Solving JS challenges using deno
[youtube] SkVqJ1SGeL0: Downloading m3u8 information
[info] SkVqJ1SGeL0: Downloading 1 format(s): 399+251
```

The last line says `Downloading 1 format(s)`, but nothing was downloaded. That line only reports which format was selected.

With `-s` you can check the following.

- Whether the URL is supported. If it is not, you get an error here.
- Which format is selected. You can see whether your `-f` and `-S` specifications do what you expect.
- Which videos of a playlist pass the filters.

`-F`, `--print`, `-j`, `--list-subs`, and `--list-thumbnails` put yt-dlp in the same state as `-s` just by being given. If you want to download as well while using them, add `--no-simulate`.

## `--skip-download`: write everything except the video

`--skip-download` skips only the download of the video. Files such as subtitles, thumbnails, and info.json are still written.

```console
$ yt-dlp --skip-download --write-subs --sub-langs ja 'https://www.youtube.com/watch?v=eRsGyueVLvQ'
```

You can use it when you want to add only subtitles later to a video you already have. If you run it with the same output template as the video, the subtitle file gets the same name as the video.

## Check whether a format can really be downloaded

What `-s` checks goes only as far as whether a format is in the list. Some formats that are in the list are refused when you try to download them. With `--check-formats`, yt-dlp actually accesses the formats it is about to choose and keeps only those that can be downloaded as candidates. Format selection takes longer by that much.

## Tell failures apart

When you call yt-dlp from a script, tell the results apart by the exit code.

| Exit code | Meaning |
|---|---|
| 0 | Everything succeeded |
| 1 | There was an error. It is also 1 when only some videos of a playlist failed |
| 2 | The options are written incorrectly |
| 100 | A restart is needed for an update |
| 101 | The run was cut off by `--max-downloads`, `--break-on-existing`, or `--break-match-filters` |

Even if there is an error partway through a playlist, yt-dlp continues with the rest and then exits with 1. The exit code does not tell you which videos failed, so combine it with `--download-archive`, so that running it again tries only the ones that failed ([`--download-archive`: download only new videos](../playlist/archive.md)).

With `-i` (`--ignore-errors`), yt-dlp ignores post-processing errors too and continues. Even if post-processing fails, the download is treated as successful.

To hide warnings, add `--no-warnings`; to hide the log, add `-q` (`--quiet`). Even with `-q`, errors still go to standard error.
