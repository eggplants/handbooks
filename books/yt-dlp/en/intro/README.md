# Overview

Typing `yt-dlp URL` is all it takes to save a video. Behind that one line, yt-dlp goes through five stages in order, and almost every option changes the behavior of one of them. Knowing the order of the stages first tells you roughly where to look among the hundreds of options.

![Extract information from the URL, select a format, download, post-process, and place the file](../images/pipeline.svg)

1. Extraction. yt-dlp reads the page or API behind the URL and gathers information such as the title, the length, and the list of available formats. The component that knows how to read one particular site is called an extractor.
2. Format selection. From the formats it gathered, yt-dlp decides which to download. Unless you say otherwise, it picks the video with the best picture quality and the audio with the best sound quality.
3. Download. yt-dlp fetches the data of the selected formats. If the video and audio are separate formats, it fetches two files.
4. Post-processing. yt-dlp processes the downloaded files, for example by merging video and audio into one file, extracting only the audio, or embedding subtitles and thumbnails. It uses ffmpeg for this.
5. Placement. yt-dlp puts the file in the destination, under a name determined by the output template.
