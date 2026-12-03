# 再生リストをタグ付きの音声ファイルにする

アルバムやライブの再生リストを、音楽プレーヤーに入れたい。音声を取り出すだけなら `-x` で済むが、そのままプレーヤーに入れると、曲名の欄にファイル名が出て、アルバムにまとまらず、順番もばらばらになる。プレーヤーが見るのは、ファイルの中のタグだからである。

次のコマンドは再生リストを一つのアルバムとして扱い、曲順とジャケットの付いた MP3 にする。例では再生リストの 9 番目と 11 番目だけを取っている。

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

できたファイルと、そのタグを確かめる。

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

## 各部分の役割

- `-x --audio-format mp3` は、音声を取り出して MP3 にする。プレーヤーが Opus や AAC を再生できるなら、`--audio-format` を外して、圧縮し直さないほうが音質がよい。
- `--embed-metadata` は、題名や投稿者をタグに書く。
- `--embed-thumbnail` は、サムネイルをジャケットとして埋め込む。
- 一つめの `--parse-metadata` は再生リストの題名を `album` というフィールドに写す。`--embed-metadata` は `album` をアルバム名のタグにする。
- 二つめの `--parse-metadata` は再生リストの中での番号を `track_number` に写す。これが曲順のタグになる。
- `-o` は、再生リストの名前のディレクトリに、番号を付けたファイル名で保存する。

`album` と `track_number` は音楽配信サイトの extractor なら最初から値を持っている。YouTube のふつうの動画は持っていないので、再生リストの情報から作っている。

## 題名からアーティストと曲名を分ける

音楽の動画の題名は「アーティスト - 曲名」の形になっていることが多い。この形から二つを取り出して、タグにする。

```console
$ yt-dlp -x --embed-metadata --parse-metadata 'title:%(artist)s - %(title)s' URL
```

`title` を読み取って、`artist` と、新しい `title` に分けている。形に合わない題名の動画では何も変わらず、もとの題名と投稿者の名前が使われる（[「`--parse-metadata` / `--replace-in-metadata`: メタデータを書き換える」](../meta/parse.md)）。

題名に付きがちな `(Official Video)` や `[MV]` のような飾りは、先に取り除いておく。

```console
$ yt-dlp -x --embed-metadata \
    --replace-in-metadata title ' *[\(\[](Official|MV|Music Video)[^\)\]]*[\)\]]' '' \
    --parse-metadata 'title:%(artist)s - %(title)s' URL
```

二つのオプションは書いた順に実行されるので、飾りを取り除いた題名がアーティストと曲名に分けられる。

## ジャケットを正方形にする

YouTube のサムネイルは横長である。音楽プレーヤーのジャケットは正方形を前提にしていることが多く、横長の画像は小さく表示されたり、端が切れたりする。`--ppa` で ffmpeg に引数を渡して、中央を正方形に切り抜ける。

```console
$ yt-dlp -x --embed-thumbnail --convert-thumbnails jpg \
    --ppa "ThumbnailsConvertor+ffmpeg_o:-c:v mjpeg -vf crop=ih:ih" URL
```

`ThumbnailsConvertor+ffmpeg_o` は、サムネイルを変換する後処理が ffmpeg を呼ぶときの、出力の側の引数、という指定である。`crop=ih:ih` は、画像の高さを一辺とする正方形に切り抜く。

## 一本の動画に入ったアルバムを曲に分ける

アルバムの全曲が一本の動画になっていて、曲ごとのチャプターが付いていることがある。`--split-chapters` で曲ごとのファイルにする。

```console
$ yt-dlp -x --split-chapters \
    -o 'chapter:%(title)s/%(section_number)02d %(section_title)s.%(ext)s' URL
```

分ける前の全体の音声ファイルも残る（[「`--split-chapters` / `--remove-chapters`: チャプターで分ける、削る」](../sections/chapters.md)）。
