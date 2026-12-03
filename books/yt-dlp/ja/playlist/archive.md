# `--download-archive`: 新しい動画だけを取る

チャンネルや再生リストを追いかけていると、同じ URL を何度も渡すことになる。yt-dlp は同じ名前のファイルがあればダウンロードを省くが、それには動画ごとの抽出が要る。500 本の再生リストなら、新しい動画が 1 本しかなくても 500 回の抽出が走る。ファイルを別の場所へ移したり、名前を変えたりしていれば、省かれずにもう一度ダウンロードされる。

`--download-archive` は、ダウンロードの済んだ動画の ID をファイルに記録する。次からは記録にある動画を抽出の前に飛ばす。

## 記録して、次から飛ばす

`--download-archive` にファイル名を渡す。ファイルがなければ作られる。

```console
$ yt-dlp -f 18 -I 9 --download-archive archive.txt 'https://www.youtube.com/playlist?list=PLav47HAVZMjnTFVZL-aImCQIC0uLZtNCz'
...
[youtube:tab] Playlist Blender Open Movies: Downloading 1 items of 18
[download] Downloading item 1 of 1
[youtube] Extracting URL: https://www.youtube.com/watch?v=apiu3pTIwuY
...
[info] apiu3pTIwuY: Downloading 1 format(s): 18
[download] Destination: The Daily Dweebs - 8K UHD Stereoscopic 3D [apiu3pTIwuY].mp4
[download] 100% of    2.06MiB in 00:00:01 at 1.45MiB/s
[download] Finished downloading playlist: Blender Open Movies
$ cat archive.txt
youtube apiu3pTIwuY
```

記録は一行に一本で、extractor の名前と動画の ID が並ぶ。ファイル名や保存先は記録されない。

対象を 9 番目と 11 番目に広げて、同じ記録ファイルでもう一度実行する。

```console
$ yt-dlp -f 18 -I 9:11:2 --download-archive archive.txt 'https://www.youtube.com/playlist?list=PLav47HAVZMjnTFVZL-aImCQIC0uLZtNCz'
...
[youtube:tab] Playlist Blender Open Movies: Downloading 2 items of 18
[download] apiu3pTIwuY: The Daily Dweebs - 8K UHD Stereoscopic 3D has already been recorded in the archive
[download] Downloading item 2 of 2
[youtube] Extracting URL: https://www.youtube.com/watch?v=SkVqJ1SGeL0
...
[download] Destination: Caminandes 3： Llamigos [SkVqJ1SGeL0].mp4
[download] 100% of    6.41MiB in 00:00:00 at 30.33MiB/s
[download] Finished downloading playlist: Blender Open Movies
$ cat archive.txt
youtube apiu3pTIwuY
youtube SkVqJ1SGeL0
```

9 番目は `has already been recorded in the archive` の一行で飛ばされた。`[youtube] Extracting URL` の行がないので、この動画のページにはアクセスしていない。

記録されるのは、ダウンロードと後処理がエラーなく終わった動画だけである。途中で失敗した動画は記録されないので、次の実行でもう一度試される。

## 記録と手元のファイルは別のもの

**記録にある動画は、手元にファイルがなくても飛ばされる。** ファイルを消しても、記録の行が残っていれば、その動画は二度とダウンロードされない。取り直したいときは、記録ファイルからその行を消す。

この性質は利点にもなる。ダウンロードしたファイルを別のディスクに移しても、見終わって消しても、記録さえ残っていれば同じ動画はもうダウンロードされない。

記録は形式も区別しない。360p で取得して記録された動画は、あとから 1080p を指定しても飛ばされる。

## `--break-on-existing`: 記録済みの動画が出たら止める

新しい順に並んだ一覧では、記録済みの動画が一本出たら、その先はすべて取得済みのはずである。`--break-on-existing` は、そこで全体を打ち切る。

```console
$ yt-dlp -f 18 -I 9:11 --download-archive archive.txt --break-on-existing 'https://www.youtube.com/playlist?list=PLav47HAVZMjnTFVZL-aImCQIC0uLZtNCz'
...
[download] apiu3pTIwuY: The Daily Dweebs - 8K UHD Stereoscopic 3D has already been recorded in the archive
[info] Encountered a video that is already in the archive, stopping due to --break-on-existing
Aborting remaining downloads
```

9 番目が記録済みだったので、10 番目と 11 番目を調べずに終わった。10 番目はまだ取得していない動画だが、それも調べられていない。**途中に取得していない動画が残っている一覧では、`--break-on-existing` は取りこぼしを起こす。** 使えるのは、新しい順に並んでいて、前回の実行が最後まで終わっている場合に限られる。

数千本あるチャンネルを毎日確かめるような場面では、一覧の取得そのものに時間がかかる。`--lazy-playlist` を一緒に付けると、一覧を先頭から少しずつ読み、打ち切った時点で残りを読まずに済む。

## シミュレーションでも記録する

`-s` や `--print` のようにダウンロードしない実行では、記録は書かれない。`--force-write-archive` を付けると、ダウンロードしなくても記録する。すでに手元にある動画を、取り直さずに「取得済み」として記録したいときに使える。

```console
$ yt-dlp -s --flat-playlist --force-write-archive --download-archive archive.txt URL
```

チャンネルを追いかけ始めるときにこれを一度実行すると、過去の動画はすべて記録済みになり、以後は新しい動画だけが取得される。
