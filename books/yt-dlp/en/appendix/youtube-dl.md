# For people moving from youtube-dl

When someone who has used youtube-dl switches to yt-dlp, the same command can give a different result. The file names change. The selected formats change. Old options stop working. yt-dlp tries to stay compatible with youtube-dl, but it has changed a number of default behaviors.

## Differences in default behavior

| Item | youtube-dl | yt-dlp | `--compat-options` to go back |
|---|---|---|---|
| File name | `TITLE-ID.EXT` | `TITLE [ID].EXT` | `filename` |
| Default selector | `bv+ba/b` | `bv*+ba/b` | `format-spec` |
| Format sorting | Prefers bitrate | Prefers resolution and codec | `format-sort` |
| On error | Stops | Moves on to the next video | `abort-on-error` |
| File modification time | Set to the server's time | Not set | `mtime-by-default` |
| The `-F` table | A simple list | A table with many columns | `list-formats` |
| Live chat | Not downloaded | Treated as a kind of subtitles | `no-live-chat` |
| Files of playlist information | Not written | Written | `no-playlist-metafiles` |
| YouTube channel URLs | The "Videos" tab | All tabs | `no-youtube-channel-redirect` |
| Character replacement in file names | Replaced by other rules | Replaced with full-width characters | `filename-sanitization` |
| `--embed-subs` with `--write-subs` | Deletes the subtitle files | Keeps the subtitle files | `no-keep-subs` |
| Certificates | The OS's | `certifi` if it is installed | `no-certifi` |

You can pass several names to `--compat-options`, separated by `,`.

```console
$ yt-dlp --compat-options filename,format-sort URL
```

There are also names that specify several behaviors at once.

| Name | Meaning |
|---|---|
| `youtube-dl` | Brings the behavior closer to youtube-dl's |
| `youtube-dlc` | Brings the behavior closer to youtube-dlc's |
| `2021` to `2025` | Uses yt-dlp's default behavior as of the end of that year |

Use a year when you want to avoid default behavior changing with yt-dlp updates. If you write `--compat-options 2025` in the configuration file, defaults that changed in 2026 or later stay as they were.

There is also a value `all`, but do not use it. It restores even behaviors that were prohibited for safety.

## youtube-dl's configuration file

yt-dlp does not read youtube-dl's configuration file, because the places where it looks for configuration files are different. Copy the contents to yt-dlp's location (`~/.config/yt-dlp/config`). Most options work as they are. After copying, run yt-dlp once with `-v` and check that no warnings appear.

## Options whose names changed

The following options still work, but there are newer ways to write them. They help when you read old scripts.

| Old option | Current form |
|---|---|
| `--get-title`, `-e` | `--print title` |
| `--get-id` | `--print id` |
| `--get-url`, `-g` | `--print urls` |
| `--get-filename` | `--print filename` |
| `--get-duration` | `--print duration_string` |
| `--get-thumbnail` | `--print thumbnail` |
| `--playlist-start NUMBER` | `-I NUMBER:` |
| `--playlist-end NUMBER` | `-I :NUMBER` |
| `--playlist-reverse` | `-I ::-1` |
| `--match-title REGEX` | `--match-filters "title ~= (?i)REGEX"` |
| `--reject-title REGEX` | `--match-filters "title !~= (?i)REGEX"` |
| `--min-views NUMBER` | `--match-filters "view_count >=? NUMBER"` |
| `--user-agent UA` | `--add-headers "User-Agent:UA"` |
| `--referer URL` | `--add-headers "Referer:URL"` |
| `--all-subs` | `--sub-langs all --write-subs` |
| `--all-formats` | `-f all` |
| `--id` | `-o "%(id)s.%(ext)s"` |
| `--metadata-from-title FORMAT` | `--parse-metadata "%(title)s:FORMAT"` |
| `--autonumber-start NUMBER` | `%(autonumber+NUMBER)s` |
| `--hls-prefer-native` | `--downloader "m3u8:native"` |
| `--hls-prefer-ffmpeg` | `--downloader "m3u8:ffmpeg"` |
| `--geo-bypass-country COUNTRY` | `--xff COUNTRY` |
| `--add-metadata` | `--embed-metadata` |
| `--write-srt`, `--srt-lang` | `--write-subs`, `--sub-langs` |
| `--rate-limit` | `--limit-rate`, `-r` |

## Options whose meaning changed or that were removed

**In youtube-dl, `-t` was the short form of `--title`. In yt-dlp, it is the short form of `--preset-alias` and takes an argument.** If an old script still has `-t`, the next argument is read as a preset name and you get an error.

The removed options and what to write instead are as follows.

| Removed option | Instead |
|---|---|
| `-t`, `--title`, `-l`, `--literal` | `-o "%(title)s-%(id)s.%(ext)s"` |
| `-A`, `--auto-number` | `-o "%(autonumber)s-%(id)s.%(ext)s"` |
| `--avconv-location` | `--ffmpeg-location` |
| `--dump-headers` | `--print-traffic` |
| `--prefer-avconv` | None. avconv is not supported |
| `--write-annotations` | None. No site has annotations any more |
| `--sponskrub` | `--sponsorblock-mark all` |
| `--sponskrub-cut` | `--sponsorblock-remove all` |
| `--youtube-skip-dash-manifest` | `--extractor-args "youtube:skip=dash"` |

## Differences in the environment

- yt-dlp requires Python 3.11 or later. It does not run on the old Pythons that youtube-dl ran on.
- yt-dlp supports only ffmpeg. avconv cannot be used.
- YouTube needs a JavaScript runtime ([Downloading from YouTube](../youtube/README.md)).

## If you use it from Python

A program that imports `youtube_dl` should be rewritten to import `yt_dlp`. The class name (`YoutubeDL`) and most of the options dictionary are shared. However, the return value of `extract_info` is no longer always a dictionary that can be turned into JSON. Where you write it out as JSON, pass it through `sanitize_info` ([Use `yt-dlp` from Python](../recipes/python.md)).
