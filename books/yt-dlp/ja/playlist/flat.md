# `--flat-playlist` / `-a`: 一覧だけを取る、URL をまとめて渡す

再生リストに何が入っているかを知りたいだけなら、動画を一本ずつ抽出する必要はない。逆に、再生リストにまとまっていない動画をまとめて取りたいこともある。

## `--flat-playlist`: 中身を抽出せずに一覧する

`--flat-playlist` を付けると、yt-dlp は再生リストの一覧を読んだところで止まり、動画ごとの抽出をしない。`--print` と組み合わせると、一覧を好きな形で取り出せる。

```console
$ yt-dlp --flat-playlist -I 1:3 --print '%(id)s %(duration_string)s %(title)s' 'https://www.youtube.com/playlist?list=PLav47HAVZMjnTFVZL-aImCQIC0uLZtNCz'
39h7ZJbRcsw 1:22 OVERGROWN - Blender Feature Film (Teaser)
l5OZu-IrXpw 6:31 SINGULARITY - Painterly Space Adventure
nV_awXI9XJY 4:21 Project Gold - Blender Stylized Rendering Showcase
```

アクセスは再生リストのページの分だけなので、18 本でも 1,000 本でも数秒で終わる。

使えるフィールドは、サイトが一覧に載せている情報に限られる。YouTube では題名、長さ、再生数、動画の URL が取れ、投稿日や形式の一覧は取れない。取れないフィールドは `NA` になる。YouTube の投稿日は `--extractor-args "youtubetab:approximate_date"` を付けると、「3 週間前」のような表示から逆算したおおよその値が入る。

`-J` と組み合わせると、一覧の全体が一つの JSON になる。集計に使う例は[「`jq` で再生リストを集計する」](../recipes/jq.md)にある。

## 一覧をファイルに書き出す

`--print-to-file` は、`--print` と同じ内容をファイルに追記する。

```console
$ yt-dlp -q --flat-playlist -I 1:3 --print-to-file '%(webpage_url)s' urls.txt 'https://www.youtube.com/playlist?list=PLav47HAVZMjnTFVZL-aImCQIC0uLZtNCz'
$ cat urls.txt
https://www.youtube.com/watch?v=39h7ZJbRcsw
https://www.youtube.com/watch?v=l5OZu-IrXpw
https://www.youtube.com/watch?v=nV_awXI9XJY
```

追記なので、同じコマンドを二度実行すると行が重なる。

## `-a`: ファイルから URL を読む

`-a`（`--batch-file`）は、ファイルに書かれた URL を上から順に処理する。

```console
$ cat urls.txt
# Blender の短編
https://www.youtube.com/watch?v=SkVqJ1SGeL0
https://www.youtube.com/watch?v=Z4C82eyhwgU

; アーカイブ
https://archive.org/details/BigBuckBunny_124
$ yt-dlp -a urls.txt --print '%(extractor)s %(id)s %(title)s'
youtube SkVqJ1SGeL0 Caminandes 3: Llamigos
youtube Z4C82eyhwgU "Caminandes 2: Gran Dillama" - Blender Animated Short
archive.org BigBuckBunny_124 Big Buck Bunny
```

一行に一つの URL を書く。`#`、`;`、`]` で始まる行はコメントとして読み飛ばされ、空行も無視される。違うサイトの URL を混ぜてよい。再生リストの URL を書けば、その中身が展開される。

ファイル名の代わりに `-` を渡すと、標準入力から読む。ほかのコマンドの出力をそのまま渡せる。

```console
$ grep -o 'https://www.youtube.com/watch?v=[A-Za-z0-9_-]*' notes.md | yt-dlp -a -
```

コマンドラインの URL と `-a` は一緒に使える。ファイルの URL が先に処理され、コマンドラインの URL はそのあとになる。

## 一覧を取ってから、選んで渡す

`--flat-playlist` で作った一覧を、編集してから `-a` で渡す、という二段階の使い方ができる。条件が込み入っていて `--match-filters` では書きにくいときに向いている。

```console
$ yt-dlp --flat-playlist --print '%(webpage_url)s %(title)s' URL > list.txt
$ $EDITOR list.txt
$ cut -d' ' -f1 list.txt | yt-dlp -a -
```

要らない行をエディターで消してから渡している。URL のあとに題名を付けておくと、どの行が何の動画かが分かる。

## 複数の URL と自動の番号

`-a` や複数の URL でまとめて取得するときは、再生リストではないので `playlist_index` が使えない。通し番号が欲しいときは `autonumber` を使う。

```console
$ yt-dlp -a urls.txt -o '%(autonumber)03d %(title)s.%(ext)s'
```

`autonumber` は、その実行でダウンロードした順に 1 から増える。実行のたびに 1 に戻るので、あとから追加で取得すると番号が重なる。
