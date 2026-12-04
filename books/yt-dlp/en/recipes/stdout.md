# Stream to standard output and pass to other commands

Sometimes you do not need to keep a file. You want to play a video you will watch only once directly in a player. You want to feed audio straight into a process that converts it to another format. Instead of saving to a file, yt-dlp can write the video data to standard output.

## `-o -`: write to standard output

If you set the output template to `-`, the data flows to standard output. The log goes to standard error, so only the video data reaches the other end of the pipe.

```console
$ yt-dlp -q -o - 'https://www.youtube.com/watch?v=SkVqJ1SGeL0' | wc -c
6723627
```

The byte count from `wc -c` is the size of the video data. `-q` is given to turn off the progress display.

## The selected format changes

**With `-o -`, the default format changes.** The data that flowed in the example above was about 6.7 MB, which is small for a 1080p video.

```console
$ yt-dlp -o - -O format_id 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
18
```

The format selected is the 360p `18`. Downloading video and audio separately and merging them needs two files, so it does not suit a pipe. So only when writing to standard output, yt-dlp prefers a format with video and audio together. The default selector changes from `bv*+ba/b` to `b/bv+ba`.

To stream at high quality, leave the download to ffmpeg. ffmpeg can download two formats, merge them as it goes, and output them as a single stream.

```console
$ yt-dlp -q -o - --downloader ffmpeg -f 'bv*[height<=360]+ba' 'https://www.youtube.com/watch?v=SkVqJ1SGeL0' | ffmpeg -v error -i - -c copy merged.mkv
$ ffprobe -v error -show_entries stream=codec_type,codec_name -of csv=p=0 merged.mkv
av1,video
opus,audio
```

The receiving ffmpeg saves the incoming data as it is into `mkv`. It contains both video and audio. This example limits the picture to 360p for the check, but with `-f 'bv*+ba/b'` you get the best quality.

## Play in a player

If the player can read from standard input, you can play while downloading.

```console
$ yt-dlp -o - URL | mpv -
$ yt-dlp -o - URL | vlc -
$ yt-dlp -o - URL | ffplay -
```

The data arrives from the start in order, so you cannot seek to a position that has not arrived yet.

## Process with another command

The other end of the pipe need not be a player. The next example downloads only the audio and converts it to MP3 with ffmpeg.

```console
$ yt-dlp -q -f ba -o - 'https://www.youtube.com/watch?v=SkVqJ1SGeL0' | ffmpeg -v error -i - audio.mp3
```

For this alone, `-x --audio-format mp3` is enough. A pipe is useful when you want processing that yt-dlp's post-processors do not have. You can chain steps such as trimming silent sections, normalizing the volume, or passing the audio to a transcription program.

## When the other end of the pipe finishes early

If the command at the other end of the pipe finishes without reading all the data, yt-dlp stops with an error.

```text
ERROR: unable to write data: [Errno 32] Broken pipe
```

This happens when you connect to a command that looks at only the beginning and finishes (`head`, or `ffprobe`, which shows only information). The purpose has been served, so you can ignore this error.

## Get only the URLs

Instead of having yt-dlp stream the data, you can also get the data's URL and have another program download it.

```console
$ yt-dlp -f 18 --print urls URL
```

You can pass the URLs it prints directly to a player or downloader. On many sites, however, the URL expires and can be used only from the same IP address it was obtained from. Some sites also need cookies or particular headers. You can check the required headers with `--print http_headers`.

**A YouTube URL contains the IP address you connected from, as text.** Showing this URL to someone is the same as showing them your IP address.
