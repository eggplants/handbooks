# Download a video from its URL

If you pass a URL with no options, yt-dlp downloads the best-quality format available and saves it in the current directory. The output runs to more than ten lines, but it lists the five stages from [Overview](../intro/README.md) one after another.

```console
$ yt-dlp 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
[youtube] Extracting URL: https://www.youtube.com/watch?v=SkVqJ1SGeL0
[youtube] SkVqJ1SGeL0: Downloading webpage
[youtube] SkVqJ1SGeL0: Downloading tv samsung player API JSON
[youtube] SkVqJ1SGeL0: Downloading visionos player API JSON
[youtube] SkVqJ1SGeL0: Downloading player 21c1f4b5-tv
[youtube] [jsc:deno] Solving JS challenges using deno
[youtube] SkVqJ1SGeL0: Downloading m3u8 information
[info] SkVqJ1SGeL0: Downloading 1 format(s): 399+251
[download] Destination: Caminandes 3： Llamigos [SkVqJ1SGeL0].f399.mp4
[download] 100% of   22.86MiB in 00:00:00 at 27.57MiB/s
[download] Destination: Caminandes 3： Llamigos [SkVqJ1SGeL0].f251.webm
[download] 100% of    2.36MiB in 00:00:00 at 22.72MiB/s
[Merger] Merging formats into "Caminandes 3： Llamigos [SkVqJ1SGeL0].webm"
Deleting original file Caminandes 3： Llamigos [SkVqJ1SGeL0].f251.webm (pass -k to keep)
Deleting original file Caminandes 3： Llamigos [SkVqJ1SGeL0].f399.mp4 (pass -k to keep)
```

The `[...]` at the start of a line is the name of the component that printed it.

- The `[youtube]` lines are the extraction stage. The YouTube extractor reads the page and the API, and Deno solves the JavaScript computation. The later examples omit this part as `...`.
- The `[info]` line is the result of format selection. `399+251` means combining the format with ID `399` and the format with ID `251`.
- The `[download]` lines are the download. The `399` video and the `251` audio are saved to separate files. In a terminal, progress is shown by overwriting the line.
- The `[Merger]` line is post-processing. ffmpeg merges the two files into one and deletes the original two.

```console
$ ls
Caminandes 3： Llamigos [SkVqJ1SGeL0].webm
```

## How the file name is decided

The file name has the form `TITLE [ID].EXT`. You can change this form with an output template ([`-o`: name files with an output template](../output/template.md)).

The title is `Caminandes 3: Llamigos`, but in the file name the `:` has become a full-width `：`. Windows file names cannot contain `:`, so yt-dlp replaces it with a similar-looking full-width character. [`--restrict-filenames` / `--trim-filenames`: restrict file names](../output/filenames.md) explains the replacement rules.

The extension depends on the selected formats. In this example the `399` video is `mp4` and the `251` audio is `webm`, and the merged result became `webm`. To choose the extension yourself, read [`--merge-output-format` / `--remux-video` / `--recode-video`: choose the container](../format/container.md).

## Pass the same URL again

Running the same command again does not repeat the download.

```console
$ yt-dlp 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
...
[info] SkVqJ1SGeL0: Downloading 1 format(s): 399+251
[download] Caminandes 3： Llamigos [SkVqJ1SGeL0].webm has already been downloaded
```

If a file already exists under the name yt-dlp is about to save, yt-dlp skips the download. **This check looks only at the file name.** Extraction still runs every time, so the site is still accessed. To skip even that access when you fetch a playlist repeatedly, use `--download-archive`, which records the IDs of the videos already downloaded ([`--download-archive`: download only new videos](../playlist/archive.md)).

To overwrite the file and download it again, add `--force-overwrites`.

## When a download stops partway

Data being downloaded is written to a file whose name ends in `.part`. If the connection drops or you stop the download with Ctrl+C, running the same command again resumes from where the `.part` file left off. To start over from the beginning instead, add `--no-continue`.

## Sites other than YouTube

Other sites work the same way. The extractor that matches the URL is selected, and only the name at the start of each line changes. The next example uses the Internet Archive, with `-F` to show only the list of formats.

```console
$ yt-dlp -F 'https://archive.org/details/BigBuckBunny_124'
[archive.org] Extracting URL: https://archive.org/details/BigBuckBunny_124
[archive.org] BigBuckBunny_124: Downloading webpage
[archive.org] BigBuckBunny_124: Downloading JSON metadata
[info] Available formats for BigBuckBunny_124:
ID EXT RESOLUTION |   FILESIZE PROTO | VCODEC  ACODEC  MORE INFO
-----------------------------------------------------------------
0  ogv 533x300    |   44.76MiB https | unknown unknown derivative
1  mp4 640x360    |   59.01MiB https | unknown unknown derivative
2  avi 1280x720   |  316.85MiB https | unknown unknown derivative
```

This site has three formats, each with video and audio together. The YouTube list is much longer than this.
