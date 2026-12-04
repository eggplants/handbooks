# Introduction

You want to rewatch a recorded talk while you are out. You want to pull just the audio from a lecture video and listen to it on your commute. You want to keep a public playlist on your own machine before it disappears. A browser alone makes all three hard, because video sites usually give you a page to play a video on but no way to save it as a file.

![URLs from several video sites go into yt-dlp and come out as files on your machine](images/overview.svg)

yt-dlp is a command-line tool that saves video and audio as files when you give it the URL of a video page. It supports more than a thousand sites, including YouTube, and its options give you fine control over which quality it picks, how files are named, and what happens to subtitles and thumbnails.

yt-dlp has hundreds of options. This book does not go through them in the order of the option list. It is organized by what you want to do, such as "download at most 720p" or "download only the videos that are new".

## Audience

This book is for readers who have run commands in a shell before. yt-dlp is written in Python, but you do not need to know Python to use it. The book does not assume any knowledge of video codecs or containers either, and explains them where they become relevant.

## Version

The explanations and examples in this book are based on yt-dlp 2026.11.23, released on November 23, 2026. Check your version with `yt-dlp --version`.

The examples were run on Linux with the same dependencies as the PyPI package, plus ffmpeg 8.1.2 and Deno 2.9.8. Video sites change from day to day, so the same command may not give you the same format IDs or file sizes as shown in this book.

## Videos used in the examples

The examples use open movies released by the Blender Foundation. They are collected in the YouTube playlist "Blender Open Movies" and published under the Creative Commons Attribution license (CC BY). Three of them appear most often.

| Video | Length | Used in |
|---|---|---|
| Caminandes 3: Llamigos | 2 min 30 s | The basic examples; it is short, so downloads finish quickly |
| Sprite Fright | 10 min 30 s | The chapter and subtitle examples |
| Sintel | 14 min 48 s | The Japanese subtitle examples |

When you try the examples yourself, start with videos like these, which may be redistributed. Whether you may download any other video depends on its rights holder and the site's terms of service.

## Conventions

Command lines start with `$` to set them apart from their output. The examples use the login name `alice` and the home directory `/home/alice`.

```console
$ yt-dlp --version
2026.11.23
```

yt-dlp's output is long. Lines that repeat the same content, and the middle of long lists, are replaced with `...`.

## Reading this book

For everyday work, the [Basic usage](basics/README.md) chapter in Part 1 is all you need. From Part 2 on, you can go straight to the part you need. To control quality and formats in detail, read [Format selection](format/README.md). To control file names and where files are saved, read [Output location and file names](output/README.md). To download playlists or channels in bulk, read [Playlists and channels](playlist/README.md). When something goes wrong with YouTube, [Downloading from YouTube](youtube/README.md) and [`-v`: investigate when something goes wrong](network/debug.md) are the places to start. Part 3 collects practical examples that combine yt-dlp with other commands.
