# Turn a playlist into tagged audio files

You want to put a playlist of an album or a live performance into a music player. If all you want is the audio, `-x` is enough, but if you put the files into the player as they are, the file name shows in the song title column, the songs do not group into an album, and the order is scrambled. This is because the player looks at the tags inside the files.

The next command treats the playlist as one album and makes MP3 files with track order and cover art. The example downloads only the 9th and 11th items of the playlist.

```console
$ yt-dlp -x --audio-format mp3 \
    --embed-metadata --embed-thumbnail \
    --parse-metadata 'playlist_title:%(album)s' \
    --parse-metadata 'playlist_index:%(track_number)s' \
    -o '%(playlist)s/%(playlist_index)02d %(title)s.%(ext)s' \
    -I 9,11 'https://www.youtube.com/playlist?list=PLav47HAVZMjnTFVZL-aImCQIC0uLZtNCz'
...
[download] Downloading item 1 of 2
...
[MetadataParser] Parsed album from '%(playlist_title)s': 'Blender Open Movies'
[MetadataParser] Parsed track_number from '%(playlist_index)s': '09'
[info] apiu3pTIwuY: Downloading 1 format(s): 251
[info] Downloading video thumbnail 41 ...
[info] Writing video thumbnail 41 to: Blender Open Movies/09 The Daily Dweebs - 8K UHD Stereoscopic 3D.webp
[download] Sleeping 4.00 seconds as required by the site...
[download] Destination: Blender Open Movies/09 The Daily Dweebs - 8K UHD Stereoscopic 3D.webm
[download] 100% of  997.13KiB in 00:00:00 at 5.67MiB/s
[ExtractAudio] Destination: Blender Open Movies/09 The Daily Dweebs - 8K UHD Stereoscopic 3D.mp3
Deleting original file Blender Open Movies/09 The Daily Dweebs - 8K UHD Stereoscopic 3D.webm (pass -k to keep)
[Metadata] Adding metadata to "Blender Open Movies/09 The Daily Dweebs - 8K UHD Stereoscopic 3D.mp3"
[ThumbnailsConvertor] Converting thumbnail "Blender Open Movies/09 The Daily Dweebs - 8K UHD Stereoscopic 3D.webp" to png
[EmbedThumbnail] ffmpeg: Adding thumbnail to "Blender Open Movies/09 The Daily Dweebs - 8K UHD Stereoscopic 3D.mp3"
[download] Downloading item 2 of 2
...
[download] Finished downloading playlist: Blender Open Movies
```

Check the resulting files and their tags.

```console
$ find . -type f | sort
./Blender Open Movies/09 The Daily Dweebs - 8K UHD Stereoscopic 3D.mp3
./Blender Open Movies/11 Caminandes 3： Llamigos.mp3
$ ffprobe -v error -show_entries format_tags=title,artist,album,track,date -of default=nw=1 */11*.mp3
TAG:album=Blender Open Movies
TAG:title=Caminandes 3: Llamigos
TAG:track=11
TAG:artist=Blender
TAG:date=2016
```

## What each part does

- `-x --audio-format mp3` extracts the audio and makes it MP3. If your player can play Opus or AAC, the sound quality is better if you leave out `--audio-format` and do not compress again.
- `--embed-metadata` writes the title and uploader into the tags.
- `--embed-thumbnail` embeds the thumbnail as the cover art.
- The first `--parse-metadata` copies the playlist's title into a field called `album`. `--embed-metadata` turns `album` into the album-name tag.
- The second `--parse-metadata` copies the number within the playlist into `track_number`. This becomes the track-order tag.
- `-o` saves the files in a directory named after the playlist, with numbered file names.

With the extractor of a music streaming site, `album` and `track_number` already have values. An ordinary YouTube video has none, so they are built here from the playlist information.

## Split the title into artist and song name

The title of a music video is often in the form "artist - song name". Extract the two from this form and make them tags.

```console
$ yt-dlp -x --embed-metadata --parse-metadata 'title:%(artist)s - %(title)s' URL
```

This reads `title` and splits it into `artist` and a new `title`. For a video whose title does not fit the form, nothing changes, and the original title and the uploader's name are used ([`--parse-metadata` / `--replace-in-metadata`: rewrite metadata](../meta/parse.md)).

Remove decorations that tend to be attached to titles, such as `(Official Video)` and `[MV]`, first.

```console
$ yt-dlp -x --embed-metadata \
    --replace-in-metadata title ' *[\(\[](Official|MV|Music Video)[^\)\]]*[\)\]]' '' \
    --parse-metadata 'title:%(artist)s - %(title)s' URL
```

The two options run in the order you write them, so the title with the decorations removed is split into artist and song name.

## Make the cover art square

YouTube thumbnails are wider than they are tall. Music players often assume square cover art, so a wide image can be shown small or have its edges cut off. You can pass arguments to ffmpeg with `--ppa` to crop a square from the center.

```console
$ yt-dlp -x --embed-thumbnail --convert-thumbnails jpg \
    --ppa "ThumbnailsConvertor+ffmpeg_o:-c:v mjpeg -vf crop=ih:ih" URL
```

`ThumbnailsConvertor+ffmpeg_o` specifies the output-side arguments for when the post-processor that converts thumbnails calls ffmpeg. `crop=ih:ih` crops to a square whose side is the height of the image.

## Split an album held in one video into songs

Sometimes all the songs of an album are in one video, with a chapter for each song. Use `--split-chapters` to make one file per song.

```console
$ yt-dlp -x --split-chapters \
    -o 'chapter:%(title)s/%(section_number)02d %(section_title)s.%(ext)s' URL
```

The whole audio file from before the split also remains ([`--split-chapters` / `--remove-chapters`: split or cut by chapter](../sections/chapters.md)).
