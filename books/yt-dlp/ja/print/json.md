# `-j` / `-J` / `--write-info-json`: JSON で受け取る

`--print` は、欲しいフィールドが分かっているときに使う。どんなフィールドがあるのかをまず知りたいときや、ほかのプログラムで加工したいときは、抽出した情報の全体を JSON で受け取る。yt-dlp が一本の動画について持っている情報は、info dict と呼ばれる一つの辞書にまとまっていて、出力テンプレートのフィールドはこの辞書のキーである。

## `-j`: 動画ごとに JSON を出力する

`-j`（`--dump-json`）は、info dict を一行の JSON として標準出力に書く。`--print` と同じく、ログは出ず、ダウンロードもしない。

そのままでは長いので、`jq` で一部を取り出して見る。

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

`formats` には、`-F` の表のもとになる形式の一覧が入っている。表に出ない値もここにある。

```console
$ yt-dlp -j 'https://www.youtube.com/watch?v=SkVqJ1SGeL0' | jq -r '.formats[] | select(.height == 720 and .protocol == "https") | "\(.format_id) \(.vcodec) \(.filesize)"'
136 avc1.4D401F 11586906
247 vp9 16833637
398 av01.0.05M.08 13425618
```

再生リストを渡すと、動画ごとに一行ずつ出力される。行ごとに独立した JSON なので、`jq` はそのまま一行ずつ処理できる。

その動画でどのフィールドが使えるかを調べるには、キーの一覧を見る。

```console
$ yt-dlp -j URL | jq 'keys'
```

## `-J`: 全体を一つの JSON にする

`-J`（`--dump-single-json`）は、渡した URL ごとに一つの JSON を出力する。再生リストなら、再生リストの情報の中に、動画の一覧が `entries` として入る。

```console
$ yt-dlp -J --flat-playlist -I 1:2 'https://www.youtube.com/playlist?list=PLav47HAVZMjnTFVZL-aImCQIC0uLZtNCz' | jq -c '{title, playlist_count, entries: [.entries[] | {id, title, duration}]}'
{"title":"Blender Open Movies","playlist_count":18,"entries":[{"id":"39h7ZJbRcsw","title":"OVERGROWN - Blender Feature Film (Teaser)","duration":82},{"id":"l5OZu-IrXpw","title":"SINGULARITY - Painterly Space Adventure","duration":391}]}
```

再生リストの題名や本数のような、再生リストそのものの情報が欲しいときは `-J` を使う。動画を一本ずつ流して処理したいときは `-j` が向いている。`-J` は、すべての動画の抽出が終わるまで何も出力しない。

## テンプレートで JSON を作る

`--print` のテンプレートでも JSON を作れる。フィールド名のところに `.{キー,キー}` と書くと、そのキーだけの辞書になる。これを型の `j` で JSON にする。

```console
$ yt-dlp -O '%(.{id,title,duration})#j' 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
{
    "id": "SkVqJ1SGeL0",
    "title": "Caminandes 3: Llamigos",
    "duration": 150
}
```

`jq` を使わずに、必要なキーだけの JSON を得られる。`#` を付けないと一行になる。`%()j` は info dict の全体で、`-j` とほぼ同じ出力になる。

## `--write-info-json`: ファイルに保存する

`--write-info-json` は、info dict を動画の隣に `.info.json` として保存する。動画と一緒に残しておけば、題名、説明文、投稿日、チャプターといった情報を、あとからいつでも取り出せる。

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

再生リストをダウンロードするときは、動画ごとの info.json のほかに、再生リストそのものの info.json も書き出される。要らなければ `--no-write-playlist-metafiles` を付ける。

**info.json には、取得したときの環境に関わる情報が入ることがある。** 形式の URL には、YouTube ならアクセスもとの IP アドレスが含まれる。yt-dlp は手元のファイル名のような内部の情報を既定で取り除くが、URL は残る。info.json を公開したり人に渡したりするときは、中身を確かめる。

コメントも保存したいときは `--write-comments` を付ける。コメントは info.json の `comments` に入る。コメントの多い動画では、取得に長い時間がかかる。

## `--load-info-json`: 保存した情報から再開する

`--load-info-json` は、URL の代わりに info.json を読み込み、抽出を省いて続きの処理を行う。

```console
$ yt-dlp --load-info-json sintel.info.json -O '%(title)s (%(duration_string)s)' -O '%(chapters.:.title)l'
Sintel - Open Movie by Blender Foundation (14:48)
Introduction, The quest for the dragon, The shaman's revelation, Conclusion and credits
```

サイトにアクセスせずに、テンプレートや形式の選び方を試せる。`-f` や `-S` の結果を何度も確かめたいときに、サイトへのアクセスを減らせる。

ダウンロードにも使えるが、info.json の中の形式の URL には期限がある。YouTube では数時間で使えなくなるので、古い info.json からのダウンロードは失敗する。動画が削除されたあとに info.json から取り戻す、という使い方はできない。
