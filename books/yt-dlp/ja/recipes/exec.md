# `--exec`: ダウンロードのあとにコマンドを実行する

ダウンロードが終わったら通知を出したい。ファイルを NAS に移したい。メディアサーバーにライブラリの更新を頼みたい。yt-dlp を呼ぶスクリプトを書いて、終わったあとに続きの処理をしてもよい。ただ、再生リストでは、一本終わるごとに処理したいことが多い。`--exec` は、yt-dlp の処理の決まった時点で、指定したコマンドを実行する。

## ファイルのパスを受け取る

`--exec` にコマンドを渡すと、ファイルを最終的な場所に置いたあとに、そのコマンドが実行される。コマンドの末尾には、ファイルのパスが付け足される。

```console
$ yt-dlp -q -f 18 --exec 'du -h' 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
6.5M	/home/alice/Videos/Caminandes 3： Llamigos [SkVqJ1SGeL0].mp4
```

`du -h` のあとにパスが付いて実行された。パスは空白や記号を含んでいても一つの引数になるよう、引用符で囲んで渡される。

パスをコマンドの途中に置きたいときは、`{}` と書く。

```console
$ mkdir done
$ yt-dlp -q -f 18 --exec 'mv {} done/' 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
$ ls done
Caminandes 3： Llamigos [SkVqJ1SGeL0].mp4
```

コマンドはシェルを通して実行されるので、`&&` やパイプも書ける。

## フィールドを渡す

コマンドの中では出力テンプレートと同じ `%(...)` の書き方でフィールドを使える。フィールドを一つでも使うと、パスは自動では付け足されなくなる。パスが要るなら、`%(filepath)q` と自分で書く。

```console
$ yt-dlp -q -f 18 -I 9 --exec 'echo video: %(title)q' 'https://www.youtube.com/playlist?list=PLav47HAVZMjnTFVZL-aImCQIC0uLZtNCz'
video: The Daily Dweebs - 8K UHD Stereoscopic 3D
```

**`--exec` の中で使える型は `q`、`d`、`i`、`f` の四つだけである。** ふつうの `s` を使うとエラーになる。

```console
$ yt-dlp -q -f 18 --exec 'echo %(title)s' 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
ERROR: Unsafe conversion(s) in exec command: 'echo %(title)s'
Conversions such as %()s are too dangerous to be used in --exec command templates; use %()q instead. See  https://github.com/yt-dlp/yt-dlp/security/advisories/GHSA-69qj-pvh9-c5wg  for details
```

題名は、動画を投稿した人が自由に決められる文字列である。`s` でそのままコマンドに埋め込むと、題名に `; rm -rf ~` のような文字列を仕込まれたとき、それがコマンドとして実行されてしまう。`q` は、値をシェルにとって安全な形に引用符で囲む。`d`、`i`、`f` は数値なので、同じ危険がない。この制限は過去のバージョンで見つかった脆弱性への対策として入った。

`%(id)s` のように、記号を含まないはずのフィールドでも、`s` は使えない。文字列はすべて `q` で渡す。

このエラーは起動の時点で出る。抽出もダウンロードも行われず、終了コードは 1 になる。

## 実行する時点を選ぶ

コマンドの先頭に `時点:` を付けると、実行する時点を変えられる。時点の名前は `--print` と同じである（[「情報を取り出す」](../print/README.md)）。`--exec` は複数回書ける。

```console
$ yt-dlp -q -f 18 --exec 'before_dl:echo start %(id)q' --exec 'echo end %(filepath)q' 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
start SkVqJ1SGeL0
end /home/alice/Videos/Caminandes 3： Llamigos [SkVqJ1SGeL0].mp4
```

よく使う時点は三つある。

| 時点 | 使い道 |
|---|---|
| `before_dl` | ダウンロードの前。開始の通知 |
| `after_move` | 既定。ファイルを置いたあと。ファイルの移動、変換、通知 |
| `playlist` | 再生リストの最後。全体が終わった通知、ライブラリの更新 |

`playlist` の時点では、フィールドが再生リストそのものの情報になる。

```console
$ yt-dlp -q -f 18 -I 9 --exec 'echo video: %(title)q' --exec 'playlist:echo playlist: %(title)q %(playlist_count)d' 'https://www.youtube.com/playlist?list=PLav47HAVZMjnTFVZL-aImCQIC0uLZtNCz'
video: The Daily Dweebs - 8K UHD Stereoscopic 3D
playlist: Blender Open Movies 18
```

## 使いどころ

再生リストの各動画が終わるたびに、デスクトップに通知を出す。

```console
$ yt-dlp --exec 'notify-send "yt-dlp" %(title)q' URL
```

ダウンロードしたファイルを、別のマシンに送ってから消す。

```console
$ yt-dlp --exec 'rsync -a --remove-source-files {} nas.example.com:videos/' URL
```

`--split-chapters` で分けたあとに、分ける前の全体のファイルを消す。

```console
$ yt-dlp --split-chapters --exec 'rm {}' URL
```

`--exec` の既定の時点は、チャプターごとのファイルができたあとである。`{}` に入るのは、分ける前の全体のファイルのパスになる。

## 設定ファイルに書くとき

`--exec` を設定ファイルに書くと、すべてのダウンロードでコマンドが実行される。特定の実行だけ止めるには、`--no-exec` を付ける。`--no-exec` は、それより前に書かれた `--exec` をすべて取り消す。

設定ファイルはカレントディレクトリからも読まれる（[「設定ファイル」](../config/README.md)）。`--exec` は任意のコマンドを実行できるので、出どころの分からない `yt-dlp.conf` があるディレクトリでは、yt-dlp を実行しない。
