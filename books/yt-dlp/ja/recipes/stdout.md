# 標準出力に流してほかのコマンドに渡す

ファイルとして残す必要がないことがある。一度見るだけの動画をプレーヤーで直接再生したい。音声を別の形式に変換する処理に、そのまま流し込みたい。yt-dlp はファイルに保存する代わりに、動画のデータを標準出力に書ける。

## `-o -`: 標準出力に書く

出力テンプレートを `-` にすると、データが標準出力に流れる。ログは標準エラー出力に出るので、パイプの先には動画のデータだけが届く。

```console
$ yt-dlp -q -o - 'https://www.youtube.com/watch?v=SkVqJ1SGeL0' | wc -c
6723627
```

`wc -c` で数えたバイト数が動画のデータの大きさである。`-q` を付けて、進み具合の表示を消している。

## 選ばれる形式が変わる

**`-o -` を付けると、既定の形式が変わる。** 上の例で流れたのは約 6.7 MB で、1080p の動画にしては小さい。

```console
$ yt-dlp -o - -O format_id 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
18
```

選ばれたのは 360p の `18` である。映像と音声を別々に取得してまとめる処理は、二つのファイルが要るので、パイプには向かない。そこで yt-dlp は標準出力に書くときだけ、映像と音声が一つになった形式を優先する。既定のセレクタが `bv*+ba/b` から `b/bv+ba` に変わる。

高い画質のまま流すには、ダウンロードを ffmpeg に任せる。ffmpeg は、二つの形式を取得しながらまとめて、一つの流れとして出力できる。

```console
$ yt-dlp -q -o - --downloader ffmpeg -f 'bv*[height<=360]+ba' 'https://www.youtube.com/watch?v=SkVqJ1SGeL0' | ffmpeg -v error -i - -c copy merged.mkv
$ ffprobe -v error -show_entries stream=codec_type,codec_name -of csv=p=0 merged.mkv
av1,video
opus,audio
```

受け取る側の ffmpeg が、流れてきたデータをそのまま `mkv` に保存している。映像と音声の両方が入っている。この例では確認のために 360p に絞ったが、`-f 'bv*+ba/b'` とすれば最高の画質になる。

## プレーヤーで再生する

標準入力から読めるプレーヤーなら、ダウンロードしながら再生できる。

```console
$ yt-dlp -o - URL | mpv -
$ yt-dlp -o - URL | vlc -
$ yt-dlp -o - URL | ffplay -
```

データは先頭から順に届くので、まだ届いていない位置へのシークはできない。

## 別のコマンドで加工する

パイプの先はプレーヤーでなくてもよい。次の例は音声だけを取得して、ffmpeg で MP3 に変換している。

```console
$ yt-dlp -q -f ba -o - 'https://www.youtube.com/watch?v=SkVqJ1SGeL0' | ffmpeg -v error -i - audio.mp3
```

これだけなら `-x --audio-format mp3` で足りる。パイプが役に立つのは、yt-dlp の後処理にない加工をしたいときである。無音の区間を削る、音量をそろえる、文字起こしのプログラムに渡す、といった処理をつなげられる。

## パイプの先が早く終わるとき

パイプの先のコマンドがデータを最後まで読まずに終わると、yt-dlp はエラーで止まる。

```text
ERROR: unable to write data: [Errno 32] Broken pipe
```

先頭の一部だけを見て終わるコマンド（`head` や、情報だけを表示する `ffprobe`）につなぐと、こうなる。目的は果たせているので、このエラーは無視してよい。

## URL だけを受け取る

データを yt-dlp に流させる代わりに、データの URL を受け取って、ほかのプログラムに取得させる方法もある。

```console
$ yt-dlp -f 18 --print urls URL
```

表示される URL はプレーヤーやダウンローダーにそのまま渡せる。ただし、多くのサイトで URL には期限があり、取得したときと同じ IP アドレスからしか使えない。Cookie や特定のヘッダーが要るサイトもある。必要なヘッダーは `--print http_headers` で確かめられる。

**YouTube の URL には、アクセスもとの IP アドレスが文字として含まれる。** この URL を人に見せるのは、自分の IP アドレスを見せるのと同じである。
