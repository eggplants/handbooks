# Use `yt-dlp` from Python

There are two ways to use yt-dlp from another program. One is to call it as a command and read the output of `--print` or `-j`. This works from any language, and you decide the form of the output. The wording of the ordinary log changes between versions, so do not parse it.

The other is to use yt-dlp as a library inside a Python program. You receive the extracted information directly as a dictionary, and you receive progress through functions. The rest of this page covers this way of using it.

When you use it as a library, you install the same package as for the command.

```console
$ python3 -m pip install "yt-dlp[default]"
```

## Fetch information

The core is the `YoutubeDL` class. You create it by passing the options as a dictionary, and fetch information with `extract_info`.

```python
import yt_dlp

URL = 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'

with yt_dlp.YoutubeDL({'quiet': True}) as ydl:
    info = ydl.extract_info(URL, download=False)

print(info['title'], info['duration'], len(info['formats']))
```

```console
$ python3 info.py
Caminandes 3: Llamigos 150 48
```

`download=False` corresponds to the command's `-s`. The `info` that comes back is a dictionary with the same contents as the output of `-j`, and its keys are the field names of output templates.

**The return value of `extract_info` sometimes cannot be turned into JSON as it is.** This is because values of other types that behave like dictionaries are mixed in. When you write it out as JSON, pass it through `sanitize_info`.

```python
import json

import yt_dlp

URL = 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'

with yt_dlp.YoutubeDL({'quiet': True}) as ydl:
    info = ydl.extract_info(URL, download=False)
    data = ydl.sanitize_info(info)

print(json.dumps({k: data[k] for k in ('id', 'title', 'duration')}))
```

```console
$ python3 dump.py
{"id": "SkVqJ1SGeL0", "title": "Caminandes 3: Llamigos", "duration": 150}
```

## Look up option names

The keys of the dictionary you pass to `YoutubeDL` are not the same as the names of the command's options. `-o` becomes `outtmpl`, `-f` becomes `format`, and `-x` becomes a post-processor setting. To look up the correspondence, use `devscripts/cli_to_api.py` in the yt-dlp repository. If you pass it command options, it prints the corresponding dictionary.

```console
$ python3 devscripts/cli_to_api.py -x --audio-format mp3 -o '%(id)s.%(ext)s'
The arguments passed translate to:
{'final_ext': 'mp3',
 'format': 'bestaudio/best',
 'outtmpl': {'default': '%(id)s.%(ext)s'},
 'postprocessors': [{'key': 'FFmpegExtractAudio',
                     'nopostoverwrites': False,
                     'preferredcodec': 'mp3',
                     'preferredquality': '5'}]}
...
```

You can first check the behavior with the command and then convert it to a dictionary with this script. You can read the list of keys by running `help(yt_dlp.YoutubeDL)` in Python.

## Download and receive progress

If you pass a list of URLs to `download`, it downloads them. The next example converts the audio to MP3 and has a function called each time a download finishes.

```python
import yt_dlp

URLS = ['https://www.youtube.com/watch?v=SkVqJ1SGeL0']


def hook(d):
    if d['status'] == 'finished':
        print('downloaded:', d['filename'])


ydl_opts = {
    'quiet': True,
    'noprogress': True,
    'format': 'bestaudio/best',
    'outtmpl': '%(id)s.%(ext)s',
    'progress_hooks': [hook],
    'postprocessors': [{
        'key': 'FFmpegExtractAudio',
        'preferredcodec': 'mp3',
    }],
}

with yt_dlp.YoutubeDL(ydl_opts) as ydl:
    error_code = ydl.download(URLS)

print('error_code:', error_code)
```

```console
$ python3 audio.py
downloaded: SkVqJ1SGeL0.webm
error_code: 0
$ ls *.mp3
SkVqJ1SGeL0.mp3
```

The functions in `progress_hooks` are also called in the middle of a download. The `status` in the argument dictionary is one of `downloading`, `finished`, and `error`, and when it is `downloading`, the dictionary holds values such as `downloaded_bytes` and `eta`.

`finished` marks the moment the download is done. Post-processing has not started yet. The file name the hook received is `SkVqJ1SGeL0.webm`, but what remains in the end is `SkVqJ1SGeL0.mp3`, converted to MP3. To receive the progress of post-processing, use `postprocessor_hooks`.

The return value of `download` corresponds to the command's exit code. 0 means success.

## Write conditions as a function

What corresponds to the command's `--match-filters` can be passed to `match_filter` as a function. The function receives the video's information and returns a reason string if the video should be skipped, or `None` if it should be downloaded.

```python
import yt_dlp

URL = 'https://www.youtube.com/playlist?list=PLav47HAVZMjnTFVZL-aImCQIC0uLZtNCz'


def shorter_than_3min(info, *, incomplete):
    duration = info.get('duration')
    if duration and duration >= 180:
        return 'too long'


ydl_opts = {
    'quiet': True,
    'extract_flat': 'in_playlist',
    'match_filter': shorter_than_3min,
}

with yt_dlp.YoutubeDL(ydl_opts) as ydl:
    info = ydl.extract_info(URL, download=False)

for entry in info['entries']:
    print(entry['id'], entry['duration'], entry['title'])
```

```console
$ python3 playlist.py
39h7ZJbRcsw 82 OVERGROWN - Blender Feature Film (Teaser)
apiu3pTIwuY 61 The Daily Dweebs - 8K UHD Stereoscopic 3D
SkVqJ1SGeL0 151 Caminandes 3: Llamigos
Z4C82eyhwgU 147 "Caminandes 2: Gran Dillama" - Blender Animated Short
```

`extract_flat` corresponds to the command's `--flat-playlist`. The playlist's information comes back as one dictionary, and the list of videos is in `entries`.

`incomplete` shows whether the information passed to the function comes from the list or is the complete information after extraction. Information from the list lacks some items, such as the upload date. Read it with `info.get()` so that missing items are tolerated.

When you want to use the command's syntax as it is, `yt_dlp.utils.match_filter_func('duration<180')` makes a function that does the same thing.

## Things to watch out for

- `YoutubeDL` raises errors as exceptions. If a video cannot be downloaded, you get `yt_dlp.utils.DownloadError`. If you do not want a playlist to stop partway, put `'ignoreerrors': True` in the options.
- When used as a library, configuration files are not read. This keeps the behavior independent of the user's settings, but you must pass cookies and proxies yourself as options.
- The official executables cannot be used as a library. Use the package installed with pip.
- yt-dlp is updated frequently. When you build it into an application, make it possible for users to update just yt-dlp. If you ship a pinned, old yt-dlp, you cannot fix it when a change to a site breaks it.
