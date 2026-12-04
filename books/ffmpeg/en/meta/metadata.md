# `-metadata` / `-map_metadata` / `-disposition`: rewrite tags

You import a file into a music player and the song title shows as "Unknown". In a video with two audio streams, the player always picks the one you do not want to hear. You are bothered that the name of the recording device remains in a video you are handing to someone. All of these are problems not of the video or audio itself, but of the additional information attached to the file.

This additional information falls into two kinds: tags, which are pairs of a key and a value, and marks that indicate the role of a stream. You rewrite tags with `-metadata` and marks with `-disposition`.

## `-metadata`: add tags

Give `-metadata` a `key=value` and it becomes a tag for the whole file.

```console
$ ffmpeg -v error -i input.mp4 -c copy -metadata title="Sample" -metadata artist=alice tagged.mp4
$ ffprobe -v error -show_entries format_tags -of default=nw=1 tagged.mp4
TAG:major_brand=isom
TAG:minor_version=512
TAG:compatible_brands=isomiso2avc1mp41
TAG:title=Sample
TAG:artist=alice
TAG:encoder=Lavf63.16.100
```

`major_brand` and the like are information the MP4 format itself carries, and `encoder` is a tag that `ffmpeg` adds automatically.

The keys you can use depend on the container. MP4 stores only certain keys (such as `title`, `artist`, `album`, `date`, and `comment`), and others are not written out. Matroska can store arbitrary keys.

If you make the value empty, you can delete the tag. Write `-metadata title=`.

## Stream tags

For tags of an individual stream, write the stream specifier after `-metadata:s:`. The ones you will use most are `language`, which gives the language, and `title`, which gives the name.

```console
$ ffmpeg -v error -i movie.mkv -map 0 -c copy -metadata:s:a:1 title="English" titled.mkv
$ ffprobe -v error -show_entries stream=index,codec_type:stream_tags=language,title -of csv=p=0 titled.mkv
0,video
1,audio,jpn
2,audio,eng,English
3,subtitle,jpn
```

For `language`, write a three-letter language code such as `jpn` or `eng`. Players look at this value to display the list of audio and subtitle streams.

## `-map_metadata`: carry over or remove tags

By default, `ffmpeg` carries the file-level tags of the first input over to the output. To carry them over from a different input, pass the input number to `-map_metadata`.

When you do not want to carry them over, write `-map_metadata -1`.

```console
$ ffmpeg -v error -i tagged.mp4 -c copy -map_metadata -1 clean.mp4
$ ffprobe -v error -show_entries format_tags -of default=nw=1 clean.mp4
TAG:major_brand=isom
TAG:minor_version=512
TAG:compatible_brands=isomiso2avc1mp41
TAG:encoder=Lavf63.16.100
```

`title` and `artist` are gone. `encoder` remains because `ffmpeg` attaches it again when it writes the file.

**`-map_metadata -1` removes only tags.** It does not remove what is visible in the picture or information embedded inside a stream. Before you hand a file to someone, check what remains with `ffprobe`.

## `-disposition`: choose the default stream

When there are several audio or subtitle streams, a player selects the stream marked `default` first. In `movie.mkv`, the Japanese audio carries the mark.

```console
$ ffprobe -v error -show_entries stream=index,codec_type:stream_tags=language:stream_disposition=default -of csv=p=0 movie.mkv
0,video,1
1,audio,1,jpn
2,audio,0,eng
3,subtitle,0,jpn
```

A `1` in the third column shows that the mark is set. To make the English audio the default, remove the mark from the Japanese one and set it on the English one.

```console
$ ffmpeg -v error -i movie.mkv -map 0 -c copy -disposition:a:0 0 -disposition:a:1 default switched.mkv
$ ffprobe -v error -show_entries stream=index,codec_type:stream_tags=language:stream_disposition=default -of csv=p=0 switched.mkv
0,video,1
1,audio,0,jpn
2,audio,1,eng
3,subtitle,0,jpn
```

`-disposition:a:0 0` is the setting that removes all marks, and `-disposition:a:1 default` is the setting that sets `default`. Besides `default`, the marks include `forced`, which denotes a subtitle that is shown forcibly. You can display the list with `ffmpeg -dispositions`.

## Rewrite rotation information

A video shot with a smartphone held upright often has its picture recorded sideways, with the information "display rotated by 90 degrees" attached. If you rewrite only this information, you can correct the display orientation without re-encoding. Pass the angle, counterclockwise, to the input option `-display_rotation`.

```console
$ ffmpeg -v error -display_rotation 90 -i input.mp4 -c copy rotated.mp4
$ ffprobe -v error -select_streams v -show_entries stream_side_data=rotation -of default=nw=1 rotated.mp4
rotation=90
```

The form `-metadata:s:v rotate=90` that appears in older explanations does not work in current `ffmpeg`. This is because rotation information is now handled as side data of the stream, not as a tag.

## Write tags to a file

When there are many tags, or when you want to edit chapters, it helps to write the tags out to a text file, edit it, and read it back in. You can write them out with `-f ffmetadata`.

```console
$ ffmpeg -v error -i tagged.mp4 -f ffmetadata meta.txt
$ cat meta.txt
;FFMETADATA1
title=Sample
artist=alice
encoder=Lavf63.16.100
```

To read the edited file back in, pass it as an input and specify that input with `-map_metadata`.

```console
$ ffmpeg -v error -i input.mp4 -i meta.txt -map_metadata 1 -c copy restored.mp4
$ ffprobe -v error -show_entries format_tags=title,artist -of default=nw=1 restored.mp4
TAG:title=Sample
TAG:artist=alice
```
