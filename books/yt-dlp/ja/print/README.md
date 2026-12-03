# 情報を取り出す

yt-dlp はダウンロードの道具だが、ダウンロードの前に集めた情報そのものにも使い道がある。動画の長さを知りたい。再生リストの題名を一覧にしたい。スクリプトから、できあがったファイルのパスを受け取りたい。こうした用途では画面に流れるログから値を拾うのではなく、欲しい値だけを決まった形で出力させる。

その中心になるのが `-O`（`--print`）である。

## `-O` / `--print`: フィールドを表示する

`-O` にフィールド名を渡すと、その値だけが表示される。

```console
$ yt-dlp --print title --print '%(duration_string)s %(resolution)s %(filesize_approx)D' 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
Caminandes 3: Llamigos
2:30 1920x1080 26M
```

値がフィールド名だけなら、そのフィールドが表示される。`%(...)s` を含んでいれば、出力テンプレートとして扱われる。書式は[「`-o`: 出力テンプレートでファイル名を決める」](../output/template.md)で説明したものがすべて使える。ファイル名と違って文字の置き換えはされないので、題名の `:` はそのまま出る。

`-O` を付けると、yt-dlp は二つの点でふだんと違う動きをする。

- ログを表示しなくなる（`--quiet` と同じ）。標準出力に出るのは、指定した値だけになる。
- ダウンロードしなくなる（`--simulate` と同じ）。

ダウンロードもしたいときは、`--no-simulate` を付ける。

`-O` は複数回書けて、書いた順に一行ずつ表示される。出力テンプレートにない、`--print` 専用のフィールドもある。

| フィールド | 内容 |
|---|---|
| `filename` | 出力テンプレートから決まるファイル名 |
| `urls` | 選ばれた形式のデータの URL。形式ごとに一行 |
| `formats_table` | `-F` と同じ表 |
| `subtitles_table` | 人が付けた字幕の表 |
| `automatic_captions_table` | 自動生成の字幕の表 |
| `thumbnails_table` | `--list-thumbnails` と同じ表 |

`urls` で得られる URL は、ほかのプレーヤーやダウンローダーに渡せる。ただし YouTube の URL は数時間で期限が切れ、取得したときと同じ IP アドレスからしか使えない。

## 表示する時点を選ぶ

`-O` の値の先頭に `時点:` を付けると、処理のどの段階で表示するかを選べる。段階が進むほど、使えるフィールドが増える。

![抽出からファイルの配置までの各段階に名前があり、その時点で表示や実行ができる](../images/when-stages.svg)

| 時点 | いつ |
|---|---|
| `pre_process` | 抽出の直後 |
| `after_filter` | `--match-filters` などの条件を通ったあと |
| `video` | 形式を選んだあと。`--print` の既定 |
| `before_dl` | ダウンロードの直前 |
| `post_process` | ダウンロードのあと |
| `after_move` | ファイルを最終的な場所に移したあと |
| `after_video` | 一本の動画の、すべての形式の処理が終わったあと |
| `playlist` | 再生リストの最後 |

`before_dl` より後ろの時点を指定すると、yt-dlp はダウンロードを行う。そうしないと、その時点に到達しないからである。

```console
$ yt-dlp -f 18 --print before_dl:'start %(id)s' --print after_move:filepath 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
start SkVqJ1SGeL0
/home/alice/Videos/Caminandes 3： Llamigos [SkVqJ1SGeL0].mp4
```

`filepath` は、ファイルが置かれた絶対パスで、`post_process` と `after_move` でだけ使える。後処理で拡張子が変わったあとの、本当の名前が入る。スクリプトからファイルの場所を受け取るには、これを使う。

`playlist` の時点では、再生リストそのものの情報がフィールドになる。

```console
$ yt-dlp --flat-playlist -I 1:2 -O '%(title)s' -O 'playlist:%(title)s (%(playlist_count)s)' 'https://www.youtube.com/playlist?list=PLav47HAVZMjnTFVZL-aImCQIC0uLZtNCz'
OVERGROWN - Blender Feature Film (Teaser)
SINGULARITY - Painterly Space Adventure
Blender Open Movies (18)
```

同じ時点の名前は `--exec`、`--parse-metadata`、`--replace-in-metadata`、`--print-to-file` でも使う。

## `--print-to-file`: ファイルに書く

`--print-to-file` は、テンプレートとファイル名の二つを引数に取り、結果をファイルに追記する。ファイル名にも出力テンプレートが使えるので、動画ごとに別のファイルへ書ける。使い方は[「`--flat-playlist` / `-a`: 一覧だけを取る、URL をまとめて渡す」](../playlist/flat.md)に例がある。

**テンプレートの中の `\t` や `\n` はタブや改行に変換されない。** 区切りにタブを使いたいときは、シェルの機能（bash や zsh の `$'\t'`）で本物のタブ文字を渡す。

## 進み具合の表示を変える

ダウンロード中の進み具合の行もテンプレートで変えられる。`--progress-template` に、`progress` と `info` の二つの辞書を使ったテンプレートを渡す。

```console
$ yt-dlp --progress-template '%(info.id)s %(progress._percent_str)s %(progress._eta_str)s' URL
```

ほかのプログラムから yt-dlp を呼んで進み具合を読み取るなら、`--newline` を付ける。進み具合が上書きではなく一行ずつ出るようになり、行単位で読み取れる。進み具合が要らなければ `--no-progress` で消せる。
