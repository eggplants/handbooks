# Overview

Renaming a video file from `.mov` to `.mp4` does not change what is inside. A player that could not play it before still cannot play it after the rename. Changing the format takes a tool that reads the file, pulls out the video and audio inside, recompresses them if necessary, and writes them out in another format.

FFmpeg is that tool. It reads and writes many formats, and the same command can also cut, shrink, and otherwise process video, so it is widely used inside software and services that handle video.

![A single file serves as the container, and streams of video, audio, and subtitles sit side by side inside it](../images/container-streams.svg)

The first thing to understand about FFmpeg is that a video file has two layers: a box, and what is in the box. `.mp4` and `.mkv` are kinds of box, which are called containers. Inside a container, the video, audio, and subtitles are each kept as an independent sequence, and each sequence is called a stream. A stream is compressed with a method such as H.264 or AAC, and that compression method is the codec.

The extension example at the start can be explained with these two layers. An extension is only the name of the container, and whether a player can play a file depends on both the container and the codecs of the streams inside it. Most `ffmpeg` options likewise fall into one of two kinds: settings for the container, and settings for a stream.
