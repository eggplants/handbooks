# `-metadata` / `-map_metadata` / `-disposition`: タグを書き換える

音楽プレーヤーに取り込んだら、曲名が「不明」になっている。音声が二本入った動画で、プレーヤーがいつも聞きたくないほうを選ぶ。人に渡す動画に、撮影した機器の名前が残っているのが気になる。これらはどれも、映像や音声そのものではなく、ファイルに付いた付加的な情報の問題である。

付加的な情報はキーと値の組であるタグと、ストリームの役割を示す印の二種類に分かれる。タグは `-metadata` で、印は `-disposition` で書き換える。

## `-metadata`: タグを付ける

`-metadata` に `キー=値` を渡すと、ファイル全体のタグになる。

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

`major_brand` などは MP4 が形式として持つ情報、`encoder` は `ffmpeg` が自動で付けるタグである。

使えるキーはコンテナによって違う。MP4 は決まったキー（`title`、`artist`、`album`、`date`、`comment` など）だけを保存し、それ以外は書き出されない。Matroska は任意のキーを保存できる。

値を空にすると、そのタグを消せる。`-metadata title=` と書く。

## ストリームのタグ

ストリームごとのタグは `-metadata:s:` に続けてストリーム指定子を書く。よく使うのは、言語を表す `language` と、名前を表す `title` である。

```console
$ ffmpeg -v error -i movie.mkv -map 0 -c copy -metadata:s:a:1 title="English" titled.mkv
$ ffprobe -v error -show_entries stream=index,codec_type:stream_tags=language,title -of csv=p=0 titled.mkv
0,video
1,audio,jpn
2,audio,eng,English
3,subtitle,jpn
```

`language` には `jpn` や `eng` のような 3 文字の言語コードを書く。プレーヤーはこの値を見て音声や字幕の一覧を表示する。

## `-map_metadata`: タグを引き継ぐ、消す

`ffmpeg` は既定で、最初の入力のファイル全体のタグを、出力に引き継ぐ。別の入力から引き継ぎたいときは、`-map_metadata` に入力の番号を渡す。

引き継ぎたくないときは、`-map_metadata -1` と書く。

```console
$ ffmpeg -v error -i tagged.mp4 -c copy -map_metadata -1 clean.mp4
$ ffprobe -v error -show_entries format_tags -of default=nw=1 clean.mp4
TAG:major_brand=isom
TAG:minor_version=512
TAG:compatible_brands=isomiso2avc1mp41
TAG:encoder=Lavf63.16.100
```

`title` と `artist` が消えた。`encoder` は `ffmpeg` が書き出すときに付け直すので、残っている。

**`-map_metadata -1` で消えるのはタグだけである。** 映像の中に写り込んだものや、ストリームの中に埋め込まれた情報までは消えない。人に渡す前に何が残っているかは、`ffprobe` で確かめる。

## `-disposition`: 既定のストリームを決める

音声や字幕が複数あるとき、プレーヤーは `default` の印が付いたストリームを最初に選ぶ。`movie.mkv` では、日本語の音声に印が付いている。

```console
$ ffprobe -v error -show_entries stream=index,codec_type:stream_tags=language:stream_disposition=default -of csv=p=0 movie.mkv
0,video,1
1,audio,1,jpn
2,audio,0,eng
3,subtitle,0,jpn
```

3 列めの `1` が、印が付いていることを示す。英語の音声を既定にするには、日本語の印を外して、英語に印を付ける。

```console
$ ffmpeg -v error -i movie.mkv -map 0 -c copy -disposition:a:0 0 -disposition:a:1 default switched.mkv
$ ffprobe -v error -show_entries stream=index,codec_type:stream_tags=language:stream_disposition=default -of csv=p=0 switched.mkv
0,video,1
1,audio,0,jpn
2,audio,1,eng
3,subtitle,0,jpn
```

`-disposition:a:0 0` が印をすべて外す指定、`-disposition:a:1 default` が `default` を付ける指定である。印には `default` のほかに、強制的に表示する字幕を表す `forced` などがある。一覧は `ffmpeg -dispositions` で表示できる。

## 回転の情報を書き換える

スマートフォンを縦に持って撮った動画は、映像そのものは横向きのまま記録され、「90 度回して表示する」という情報が付いていることが多い。この情報だけを書き換えれば、再エンコードせずに表示の向きを直せる。入力のオプション `-display_rotation` に、反時計回りの角度を渡す。

```console
$ ffmpeg -v error -display_rotation 90 -i input.mp4 -c copy rotated.mp4
$ ffprobe -v error -select_streams v -show_entries stream_side_data=rotation -of default=nw=1 rotated.mp4
rotation=90
```

古い解説にある `-metadata:s:v rotate=90` という書き方は、今の `ffmpeg` では働かない。回転の情報はタグではなく、ストリームの付加データとして扱われるようになったためである。

## タグをファイルに書き出す

タグが多いときや、チャプターを編集したいときは、タグをテキストファイルに書き出して編集し、読み込ませるとよい。`-f ffmetadata` で書き出せる。

```console
$ ffmpeg -v error -i tagged.mp4 -f ffmetadata meta.txt
$ cat meta.txt
;FFMETADATA1
title=Sample
artist=alice
encoder=Lavf63.16.100
```

編集したファイルを読み込ませるには、入力として渡して、`-map_metadata` でその入力を指定する。

```console
$ ffmpeg -v error -i input.mp4 -i meta.txt -map_metadata 1 -c copy restored.mp4
$ ffprobe -v error -show_entries format_tags=title,artist -of default=nw=1 restored.mp4
TAG:title=Sample
TAG:artist=alice
```
