# Summary

- [Introduction](README.md)

## Part 1: Getting started

- [Overview](intro/README.md)
  - [What `yt-dlp` is](intro/what.md)
  - [Requirements](intro/requirements.md)
  - [Installing `yt-dlp`](intro/install.md)
- [Basic usage](basics/README.md)
  - [Download a video from its URL](basics/download.md)
  - [`-F` / `-f`: list and choose formats](basics/formats.md)
  - [`-x` / `-t`: extract only the audio](basics/audio.md)

## Part 2: Using yt-dlp

- [Format selection](format/README.md)
  - [`-f`: specify formats with selectors](format/selector.md)
  - [`-f` filters: narrow formats by condition](format/filter.md)
  - [`-S`: reorder the criteria for "best"](format/sort.md)
  - [`--merge-output-format` / `--remux-video` / `--recode-video`: choose the container](format/container.md)
- [Output location and file names](output/README.md)
  - [`-o`: name files with an output template](output/template.md)
  - [`-P`: set separate locations for output and temporary files](output/paths.md)
  - [`--restrict-filenames` / `--trim-filenames`: restrict file names](output/filenames.md)
- [Playlists and channels](playlist/README.md)
  - [`-I`: download part of a playlist](playlist/items.md)
  - [`--match-filters` / `--dateafter`: download only the videos that match conditions](playlist/filter.md)
  - [`--download-archive`: download only new videos](playlist/archive.md)
  - [`--flat-playlist` / `-a`: get only the list, pass URLs in bulk](playlist/flat.md)
- [Subtitles and metadata](meta/README.md)
  - [`--write-subs` / `--embed-subs`: get subtitles](meta/subs.md)
  - [`--embed-thumbnail` / `--embed-metadata`: embed thumbnails and tags](meta/embed.md)
  - [`--parse-metadata` / `--replace-in-metadata`: rewrite metadata](meta/parse.md)
- [Working with parts of a video](sections/README.md)
  - [`--split-chapters` / `--remove-chapters`: split or cut by chapter](sections/chapters.md)
  - [`--sponsorblock-mark` / `--sponsorblock-remove`: handle sponsor segments](sections/sponsorblock.md)
- [Extracting information](print/README.md)
  - [`-j` / `-J` / `--write-info-json`: receive JSON](print/json.md)
  - [`-s` / `--skip-download`: check without downloading](print/simulate.md)
- [Configuration files](config/README.md)
  - [`--alias` / `-t`: name a set of options](config/alias.md)
- [Videos that require login](auth/README.md)
  - [`--netrc` / `-u`: log in with a username and password](auth/netrc.md)
- [Downloading from YouTube](youtube/README.md)
  - [`--extractor-args`: specify the client and PO Token](youtube/clients.md)
- [Tuning the connection and troubleshooting](network/README.md)
  - [`-r` / `--sleep-interval`: limit speed and intervals](network/rate.md)
  - [`-R` / `-N` / `--downloader`: retries and parallel downloads](network/retry.md)
  - [`-v`: investigate when something goes wrong](network/debug.md)

## Part 3: Recipes

- [Turn a playlist into tagged audio files](recipes/music.md)
- [Fetch a channel's new videos regularly](recipes/cron.md)
- [Summarize a playlist with `jq`](recipes/jq.md)
- [Stream to standard output and pass to other commands](recipes/stdout.md)
- [`--exec`: run a command after the download](recipes/exec.md)
- [Use `yt-dlp` from Python](recipes/python.md)

## Appendix

- [Option quick reference](appendix/options.md)
- [Output template fields](appendix/fields.md)
- [Configuration files and environment variables](appendix/config.md)
- [For people moving from youtube-dl](appendix/youtube-dl.md)
