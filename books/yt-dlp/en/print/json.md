# `-j` / `-J` / `--write-info-json`: receive JSON

`--print` is for when you know which fields you want. When you first want to find out what fields exist, or want to process the data with another program, receive all of the extracted information as JSON. The information yt-dlp holds about one video is collected in a single dictionary called the info dict, and the fields of output templates are the keys of this dictionary.

## `-j`: output JSON for each video

`-j` (`--dump-json`) writes the info dict to standard output as one line of JSON. Like `--print`, it shows no log and does not download.

It is long as it is, so use `jq` to pull out a part and look at that.

```console
$ yt-dlp -j 'https://www.youtube.com/watch?v=SkVqJ1SGeL0' | jq '{id, title, duration, upload_date, n_formats: (.formats | length)}'
{
  "id": "SkVqJ1SGeL0",
  "title": "Caminandes 3: Llamigos",
  "duration": 150,
  "upload_date": "20160130",
  "n_formats": 48
}
```

`formats` holds the list of formats that the `-F` table is built from. Values that do not appear in the table are here too.

```console
$ yt-dlp -j 'https://www.youtube.com/watch?v=SkVqJ1SGeL0' | jq -r '.formats[] | select(.height == 720 and .protocol == "https") | "\(.format_id) \(.vcodec) \(.filesize)"'
136 avc1.4D401F 11586906
247 vp9 16833637
398 av01.0.05M.08 13425618
```

If you pass a playlist, one line is output per video. Each line is independent JSON, so `jq` can process it line by line as is.

To find out which fields are available for a video, look at the list of keys.

```console
$ yt-dlp -j URL | jq 'keys'
```

## `-J`: make one JSON document of everything

`-J` (`--dump-single-json`) outputs one JSON document for each URL you pass. For a playlist, the list of videos is in the playlist's information as `entries`.

```console
$ yt-dlp -J --flat-playlist -I 1:2 'https://www.youtube.com/playlist?list=PLav47HAVZMjnTFVZL-aImCQIC0uLZtNCz' | jq -c '{title, playlist_count, entries: [.entries[] | {id, title, duration}]}'
{"title":"Blender Open Movies","playlist_count":18,"entries":[{"id":"39h7ZJbRcsw","title":"OVERGROWN - Blender Feature Film (Teaser)","duration":82},{"id":"l5OZu-IrXpw","title":"SINGULARITY - Painterly Space Adventure","duration":391}]}
```

Use `-J` when you want information about the playlist itself, such as its title and number of videos. `-j` suits streaming the videos one by one and processing each. `-J` outputs nothing until the extraction of all the videos is finished.

## Make JSON with a template

You can make JSON with a `--print` template too. If you write `.{KEY,KEY}` where the field name goes, you get a dictionary of only those keys. Turn it into JSON with the `j` type.

```console
$ yt-dlp -O '%(.{id,title,duration})#j' 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
{
    "id": "SkVqJ1SGeL0",
    "title": "Caminandes 3: Llamigos",
    "duration": 150
}
```

You can get JSON of only the keys you need, without `jq`. Without the `#`, the output is on one line. `%()j` is the whole info dict, and gives almost the same output as `-j`.

## `--write-info-json`: save to a file

`--write-info-json` saves the info dict next to the video as `.info.json`. If you keep it with the video, you can retrieve information such as the title, description, upload date, and chapters at any time later.

```console
$ yt-dlp -q --skip-download --write-info-json -o sintel 'https://www.youtube.com/watch?v=eRsGyueVLvQ'
$ ls
sintel.info.json
$ jq -r '.chapters[] | "\(.start_time)\t\(.title)"' sintel.info.json
0	Introduction
93	The quest for the dragon
433	The shaman's revelation
745	Conclusion and credits
```

When you download a playlist, an info.json for the playlist itself is written in addition to the info.json of each video. If you do not need it, add `--no-write-playlist-metafiles`.

**An info.json can contain information about the environment it was obtained in.** On YouTube, the format URLs include the IP address you connected from. By default yt-dlp removes internal information such as local file names, but the URLs remain. Check the contents before you publish an info.json or hand it to someone.

To save comments too, add `--write-comments`. The comments go into `comments` in the info.json. For a video with many comments, downloading them takes a long time.

## `--load-info-json`: resume from saved information

`--load-info-json` reads an info.json instead of a URL and carries out the remaining processing, skipping extraction.

```console
$ yt-dlp --load-info-json sintel.info.json -O '%(title)s (%(duration_string)s)' -O '%(chapters.:.title)l'
Sintel - Open Movie by Blender Foundation (14:48)
Introduction, The quest for the dragon, The shaman's revelation, Conclusion and credits
```

You can try templates and format selections without accessing the site. When you want to check the results of `-f` and `-S` many times, this reduces the number of requests to the site.

You can use it for downloading too, but the format URLs inside an info.json expire. On YouTube they become unusable after a few hours, so downloading from an old info.json fails. You cannot use it to recover a video from an info.json after the video has been deleted.
