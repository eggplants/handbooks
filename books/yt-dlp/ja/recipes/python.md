# Python から使う

ほかのプログラムから yt-dlp を使う方法は二つある。一つは、コマンドとして呼び出して、`--print` や `-j` の出力を読む方法である。どの言語からでも使え、出力の形は自分で決められる。ふつうのログの文面はバージョンによって変わるので、読み取りの対象にしない。

もう一つは、Python のプログラムの中で、yt-dlp をライブラリとして使う方法である。抽出した情報を辞書として直接受け取れ、進み具合を関数で受け取れる。以下は、こちらの使い方である。

ライブラリとして使うときも、コマンドと同じパッケージを入れればよい。

```console
$ python3 -m pip install "yt-dlp[default]"
```

## 情報を取得する

中心になるのは `YoutubeDL` クラスである。オプションを辞書で渡して作り、`extract_info` で情報を取得する。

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

`download=False` は、コマンドの `-s` にあたる。返ってくる `info` は `-j` で出力されるのと同じ内容の辞書で、キーは出力テンプレートのフィールド名である。

**`extract_info` の返り値は、そのままでは JSON にできないことがある。** 中に、辞書のように振る舞う別の型の値が混ざるからである。JSON に書き出すときは、`sanitize_info` を通す。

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

## オプションの名前を調べる

`YoutubeDL` に渡す辞書のキーはコマンドのオプションの名前と同じではない。`-o` は `outtmpl`、`-f` は `format`、`-x` は後処理の設定になる。対応を調べるには、yt-dlp のリポジトリにある `devscripts/cli_to_api.py` を使う。コマンドのオプションを渡すと、対応する辞書を表示する。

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

コマンドで動きを確かめてから、このスクリプトで辞書に直す、という進め方ができる。キーの一覧は Python で `help(yt_dlp.YoutubeDL)` を実行すると読める。

## ダウンロードして、進み具合を受け取る

`download` に URL のリストを渡すと、ダウンロードする。次の例は音声を MP3 にし、ダウンロードが終わるたびに関数を呼ばせている。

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

`progress_hooks` の関数はダウンロードの途中にも呼ばれる。引数の辞書の `status` は `downloading`、`finished`、`error` のどれかで、`downloading` のときは `downloaded_bytes` や `eta` が入っている。

`finished` は、ダウンロードが終わった時点を表す。後処理はまだ始まっていない。フックが受け取ったファイル名は `SkVqJ1SGeL0.webm` だが、最後に残ったのは MP3 に変換された `SkVqJ1SGeL0.mp3` である。後処理の進み具合を受け取るには、`postprocessor_hooks` を使う。

`download` の返り値はコマンドの終了コードにあたる。0 なら成功である。

## 条件を関数で書く

コマンドの `--match-filters` にあたるものは、`match_filter` に関数として渡せる。関数は動画の情報を受け取り、飛ばすなら理由の文字列を、取るなら `None` を返す。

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

`extract_flat` はコマンドの `--flat-playlist` にあたる。再生リストの情報は一つの辞書で返り、動画の一覧は `entries` に入る。

`incomplete` は、関数に渡された情報が一覧からのものか、抽出を終えた完全なものかを表す。一覧の情報には、投稿日のように欠けている項目がある。欠けていてよいように、`info.get()` で読む。

コマンドの書き方をそのまま使いたいときは、`yt_dlp.utils.match_filter_func('duration<180')` が、同じ働きの関数を作る。

## 気をつけること

- `YoutubeDL` は、エラーを例外として投げる。動画が取得できなければ `yt_dlp.utils.DownloadError` になる。再生リストの途中で止めたくないときは、オプションに `'ignoreerrors': True` を入れる。
- ライブラリとして使うと、設定ファイルは読まれない。ユーザーの設定に左右されない反面、Cookie やプロキシはオプションとして自分で渡す。
- 公式の実行ファイルはライブラリとしては使えない。pip で入れたパッケージを使う。
- yt-dlp は頻繁に更新される。アプリケーションに組み込むときは、利用者の側で yt-dlp だけを更新できるようにしておく。古い yt-dlp を固定して配ると、サイトの変更で動かなくなったときに直せない。
