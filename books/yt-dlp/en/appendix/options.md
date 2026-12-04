# Option quick reference

These tables let you start from what you want to do and look up the option to use and the page that explains it. The list of all options is shown by `yt-dlp --help`.

## Formats and quality

| What you want | Option | Explained in |
|---|---|---|
| List the available formats | `-F` | [`-F` / `-f`: list and choose formats](../basics/formats.md) |
| Limit to 720p | `-S res:720` | [`-S`: reorder the criteria for "best"](../format/sort.md) |
| Make it as small as possible | `-S +size,+br` | [`-S`: reorder the criteria for "best"](../format/sort.md) |
| Make an `mp4` that plays on any device | `-t mp4` | [`--merge-output-format` / `--remux-video` / `--recode-video`: choose the container](../format/container.md) |
| Exclude a particular codec | `-f 'bv*[vcodec!*=av01]+ba/b'` | [`-f` filters: narrow formats by condition](../format/filter.md) |
| Save video and audio separately | `-f 'bv,ba'` | [`-f`: specify formats with selectors](../format/selector.md) |
| Extract only the audio | `-x` | [`-x` / `-t`: extract only the audio](../basics/audio.md) |
| Make an MP3 | `-t mp3` | [`-x` / `-t`: extract only the audio](../basics/audio.md) |

## Destination and file names

| What you want | Option | Explained in |
|---|---|---|
| Decide the form of the file name | `-o TEMPLATE` | [`-o`: name files with an output template](../output/template.md) |
| Decide the destination | `-P DIRECTORY` | [`-P`: set separate locations for output and temporary files](../output/paths.md) |
| Put temporary files in a different place | `-P temp:DIRECTORY` | [`-P`: set separate locations for output and temporary files](../output/paths.md) |
| Limit file names to ASCII only | `--restrict-filenames` | [`--restrict-filenames` / `--trim-filenames`: restrict file names](../output/filenames.md) |
| Check the file name that will result | `--print filename` | [Output location and file names](../output/README.md) |
| Receive the path of the finished file | `--print after_move:filepath` | [Extracting information](../print/README.md) |
| Overwrite and download again | `--force-overwrites` | [`--restrict-filenames` / `--trim-filenames`: restrict file names](../output/filenames.md) |

## Playlists and channels

| What you want | Option | Explained in |
|---|---|---|
| Select a part by number | `-I 1:5` | [`-I`: download part of a playlist](../playlist/items.md) |
| Download only the video from a URL that points to both a video and a playlist | `--no-playlist` | [Playlists and channels](../playlist/README.md) |
| Narrow by upload date | `--dateafter DATE` | [`--match-filters` / `--dateafter`: download only the videos that match conditions](../playlist/filter.md) |
| Narrow by length or title | `--match-filters CONDITION` | [`--match-filters` / `--dateafter`: download only the videos that match conditions](../playlist/filter.md) |
| Skip videos already downloaded | `--download-archive FILE` | [`--download-archive`: download only new videos](../playlist/archive.md) |
| Get only the list of contents | `--flat-playlist` | [`--flat-playlist` / `-a`: get only the list, pass URLs in bulk](../playlist/flat.md) |
| Read URLs from a file | `-a FILE` | [`--flat-playlist` / `-a`: get only the list, pass URLs in bulk](../playlist/flat.md) |

## Subtitles, thumbnails, and metadata

| What you want | Option | Explained in |
|---|---|---|
| Write subtitles to files | `--write-subs --sub-langs ja` | [`--write-subs` / `--embed-subs`: get subtitles](../meta/subs.md) |
| Embed subtitles in the video | `--embed-subs` | [`--write-subs` / `--embed-subs`: get subtitles](../meta/subs.md) |
| Get automatically generated subtitles | `--write-auto-subs` | [`--write-subs` / `--embed-subs`: get subtitles](../meta/subs.md) |
| Embed the thumbnail | `--embed-thumbnail` | [`--embed-thumbnail` / `--embed-metadata`: embed thumbnails and tags](../meta/embed.md) |
| Write the title and uploader into tags | `--embed-metadata` | [`--embed-thumbnail` / `--embed-metadata`: embed thumbnails and tags](../meta/embed.md) |
| Rewrite the title | `--replace-in-metadata` | [`--parse-metadata` / `--replace-in-metadata`: rewrite metadata](../meta/parse.md) |
| Keep all the information as JSON | `--write-info-json` | [`-j` / `-J` / `--write-info-json`: receive JSON](../print/json.md) |

## Parts of a video

| What you want | Option | Explained in |
|---|---|---|
| Download only a part by specifying times | `--download-sections '*1:00-2:00'` | [Working with parts of a video](../sections/README.md) |
| Split into files by chapter | `--split-chapters` | [`--split-chapters` / `--remove-chapters`: split or cut by chapter](../sections/chapters.md) |
| Remove sponsor segments | `--sponsorblock-remove sponsor` | [`--sponsorblock-mark` / `--sponsorblock-remove`: handle sponsor segments](../sections/sponsorblock.md) |
| Make the cuts accurate | `--force-keyframes-at-cuts` | [Working with parts of a video](../sections/README.md) |

## Checking and investigating

| What you want | Option | Explained in |
|---|---|---|
| Try without downloading | `-s` | [`-s` / `--skip-download`: check without downloading](../print/simulate.md) |
| Show field values | `-O FIELD` | [Extracting information](../print/README.md) |
| Output the information as JSON | `-j` | [`-j` / `-J` / `--write-info-json`: receive JSON](../print/json.md) |
| Print a detailed log | `-v` | [`-v`: investigate when something goes wrong](../network/debug.md) |
| Ignore configuration files | `--ignore-config` | [Configuration files](../config/README.md) |

## Connection

| What you want | Option | Explained in |
|---|---|---|
| Go through a proxy | `--proxy URL` | [Tuning the connection and troubleshooting](../network/README.md) |
| Use the browser's cookies | `--cookies-from-browser firefox` | [Videos that require login](../auth/README.md) |
| Limit the speed | `-r 2M` | [`-r` / `--sleep-interval`: limit speed and intervals](../network/rate.md) |
| Wait between requests | `-t sleep` | [`-r` / `--sleep-interval`: limit speed and intervals](../network/rate.md) |
| Increase the number of retries | `-R RETRIES` | [`-R` / `-N` / `--downloader`: retries and parallel downloads](../network/retry.md) |
| Download fragments in parallel | `-N 4` | [`-R` / `-N` / `--downloader`: retries and parallel downloads](../network/retry.md) |
| Specify the JavaScript runtime | `--js-runtimes node` | [Downloading from YouTube](../youtube/README.md) |

## Options not covered in this book

The following options are not explained in the main text.

| Option | Meaning |
|---|---|
| `--live-from-start` | Downloads a live stream from the start of the broadcast. It is an experimental feature, and the supported sites are limited |
| `--wait-for-video SECONDS` | Waits for a scheduled video to start, checking at the specified interval |
| `--mark-watched` | Marks the downloaded video as watched on the site. Requires login |
| `--concat-playlist` | Joins the videos of a playlist into one |
| `--write-link` | Creates a shortcut file to the video's page |
| `--xattrs` | Writes metadata into the file's extended attributes |
| `--mtime` | Sets the file's modification time to the time the server reports |
| `--use-extractors NAME` | Limits which extractors are used |
| `--color` | Decides whether to color the output |
| `--enable-file-urls` | Accepts `file://` URLs. Disabled by default for safety |
