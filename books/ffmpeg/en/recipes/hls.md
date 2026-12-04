# Split into HLS

If you deliver a long video as a single MP4, it is hard for viewers to start playback partway through, and the picture quality cannot be lowered when the connection gets slower. HLS (HTTP Live Streaming) is a delivery method in which the video is divided into small files of a few seconds each and placed together with a text file that lists them. You can deliver it just by placing the files on an ordinary web server.

![ffmpeg splits the video into segments of a few seconds and writes their list to a playlist](../images/hls.svg)

The divided files are called segments and the list is called a playlist. The player reads the playlist and fetches only the segments it needs, in order.

## Split

If you make the output extension `.m3u8`, `ffmpeg` writes HLS.

```console
$ mkdir hls
$ ffmpeg -v error -i input.mp4 -c:v libx264 -crf 23 -g 60 -keyint_min 60 -sc_threshold 0 -c:a aac -b:a 128k -hls_time 2 -hls_playlist_type vod -hls_segment_filename "hls/seg%03d.ts" hls/index.m3u8
$ ls hls
index.m3u8
seg000.ts
seg001.ts
seg002.ts
seg003.ts
seg004.ts
```

The 10-second video became five segments of 2 seconds each. The content of the playlist is text like the following.

```console
$ cat hls/index.m3u8
#EXTM3U
#EXT-X-VERSION:3
#EXT-X-TARGETDURATION:2
#EXT-X-MEDIA-SEQUENCE:0
#EXT-X-PLAYLIST-TYPE:VOD
#EXTINF:2.000000,
seg000.ts
#EXTINF:2.000000,
seg001.ts
#EXTINF:2.000000,
seg002.ts
#EXTINF:2.000000,
seg003.ts
#EXTINF:2.000000,
seg004.ts
#EXT-X-ENDLIST
```

A `#EXTINF` line gives the length of a segment, and the line after it gives the file name. The final `#EXT-X-ENDLIST` shows that no more segments will be added.

| Option | Meaning |
|---|---|
| `-hls_time 2` | The target length of a segment (seconds). The default is 2 |
| `-hls_playlist_type vod` | Writes it as a recorded video. All segments are listed in the playlist |
| `-hls_segment_filename` | The file name of the segments. `%03d` becomes the sequence number |

**Without `-hls_playlist_type vod`, the playlist keeps only the last 5 segments.** By default, the HLS output of `ffmpeg` assumes a live stream and drops old segments from the list. When you split a recorded video, add `-hls_playlist_type vod` or `-hls_list_size 0`.

## Align the keyframes

`-g 60 -keyint_min 60 -sc_threshold 0` is a setting for placing keyframes at exactly every 60 frames, that is, every 2 seconds.

A segment must start at a keyframe. `ffmpeg` cuts a segment at the first keyframe after the length given by `-hls_time` has passed. If the keyframe interval is long, the segments get long too. Splitting `input.mp4` without re-encoding shows this.

```console
$ mkdir copy
$ ffmpeg -v error -i input.mp4 -c copy -hls_time 2 -hls_playlist_type vod -hls_segment_filename "copy/seg%03d.ts" copy/index.m3u8
$ grep EXTINF copy/index.m3u8
#EXTINF:8.333333,
#EXTINF:1.666667,
```

Although 2 seconds was specified, only two segments came out, of 8.33 seconds and 1.67 seconds. This is because `input.mp4` has keyframes only at 0 seconds and 8.33 seconds.

The three options play the following roles.

| Option | Meaning |
|---|---|
| `-g 60` | Sets the maximum keyframe interval to 60 frames |
| `-keyint_min 60` | Sets the minimum interval to 60 frames as well |
| `-sc_threshold 0` | Prevents adding keyframes at scene changes |

Change the value to suit the segment length: 60 if the frame rate is 30 frames per second, 48 if it is 24 frames per second.

## Use fMP4 segments

By default, the segment format is MPEG-TS (`.ts`). With `-hls_segment_type fmp4`, the segments are in a format that splits an MP4 (fMP4). Use this when delivering H.265 or AV1 over HLS.

```console
$ mkdir fmp4
$ ffmpeg -v error -i input.mp4 -c:v libx264 -crf 23 -g 60 -keyint_min 60 -sc_threshold 0 -c:a aac -b:a 128k -hls_time 2 -hls_playlist_type vod -hls_segment_type fmp4 -hls_segment_filename "fmp4/seg%03d.m4s" fmp4/index.m3u8
$ ls fmp4
index.m3u8
init.mp4
seg000.m4s
seg001.m4s
seg002.m4s
seg003.m4s
seg004.m4s
```

Besides the segments, `init.mp4` is created. It is a file that gathers the information common to all segments, and the playlist refers to it.

## Check the result

A playlist can be read directly as input by `ffprobe` and `ffmpeg`. Check that the total length is the same as the original.

```console
$ ffprobe -v error -show_entries format=format_name,duration -of default=nw=1 hls/index.m3u8
format_name=hls
duration=10.000000
```

Turning HLS back into a single MP4 is also just a matter of using the playlist as the input.

```console
$ ffmpeg -v error -i hls/index.m3u8 -c copy restored.mp4
$ ffprobe -v error -show_entries format=duration -of default=nw=1 restored.mp4
duration=10.026667
```

## Play

Safari can play HLS if you just write the playlist URL in the `src` of a `<video>` element. In other browsers, you play it with a JavaScript player library. Although you can deliver it just by placing the files, check that the server is configured to return `.m3u8` and `.ts` as the correct types of data.

For delivery that switches picture quality to suit the connection, you prepare several HLS sets with different resolutions and bitrates and make one more playlist that gathers them. You can make them all at once with `-var_stream_map` and `-master_pl_name` of `ffmpeg`, but this book does not cover that.
