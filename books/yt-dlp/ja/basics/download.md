# URL を渡してダウンロードする

オプションを何も付けずに URL を渡すと、yt-dlp は選べるなかでいちばん品質のよい形式を取得して、カレントディレクトリに保存する。出力は十数行あるが、[「イントロダクション」](../intro/README.md)で見た五つの段階がそのまま順に並んでいる。

```console
$ yt-dlp 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
[youtube] Extracting URL: https://www.youtube.com/watch?v=SkVqJ1SGeL0
[youtube] SkVqJ1SGeL0: Downloading webpage
[youtube] SkVqJ1SGeL0: Downloading tv samsung player API JSON
[youtube] SkVqJ1SGeL0: Downloading visionos player API JSON
[youtube] SkVqJ1SGeL0: Downloading player 21c1f4b5-tv
[youtube] [jsc:deno] Solving JS challenges using deno
[youtube] SkVqJ1SGeL0: Downloading m3u8 information
[info] SkVqJ1SGeL0: Downloading 1 format(s): 399+251
[download] Destination: Caminandes 3： Llamigos [SkVqJ1SGeL0].f399.mp4
[download] 100% of   22.86MiB in 00:00:00 at 27.57MiB/s
[download] Destination: Caminandes 3： Llamigos [SkVqJ1SGeL0].f251.webm
[download] 100% of    2.36MiB in 00:00:00 at 22.72MiB/s
[Merger] Merging formats into "Caminandes 3： Llamigos [SkVqJ1SGeL0].webm"
Deleting original file Caminandes 3： Llamigos [SkVqJ1SGeL0].f251.webm (pass -k to keep)
Deleting original file Caminandes 3： Llamigos [SkVqJ1SGeL0].f399.mp4 (pass -k to keep)
```

行の先頭の `[...]` はその行を出した部品の名前である。

- `[youtube]` の行は抽出にあたる。YouTube の extractor がページと API を読み、Deno で JavaScript の計算を解いている。以降の実行例ではこの部分を `...` と省く。
- `[info]` の行は形式の選択の結果である。`399+251` は、ID が `399` の形式と `251` の形式を組み合わせる、という意味になる。
- `[download]` の行はダウンロードである。`399` の映像と `251` の音声を、それぞれ別のファイルに保存している。端末では、進み具合がこの行に上書きで表示される。
- `[Merger]` の行は後処理である。ffmpeg で二つのファイルを一つにまとめ、もとの二つを消している。

```console
$ ls
Caminandes 3： Llamigos [SkVqJ1SGeL0].webm
```

## ファイル名の決まり方

ファイル名は `題名 [ID].拡張子` の形になる。この形は出力テンプレートで変えられる（[「`-o`: 出力テンプレートでファイル名を決める」](../output/template.md)）。

題名は `Caminandes 3: Llamigos` だが、ファイル名では `:` が全角の `：` になっている。`:` は Windows のファイル名に使えないので、yt-dlp は見た目の近い全角の文字に置き換える。置き換えの規則は[「`--restrict-filenames` / `--trim-filenames`: ファイル名を制限する」](../output/filenames.md)で説明する。

拡張子は選ばれた形式で決まる。この例では映像の `399` が `mp4`、音声の `251` が `webm` で、まとめた結果は `webm` になった。拡張子を決めたいときは[「`--merge-output-format` / `--remux-video` / `--recode-video`: コンテナを決める」](../format/container.md)を読む。

## 同じ URL をもう一度渡す

同じコマンドをもう一度実行しても、ダウンロードは繰り返されない。

```console
$ yt-dlp 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
...
[info] SkVqJ1SGeL0: Downloading 1 format(s): 399+251
[download] Caminandes 3： Llamigos [SkVqJ1SGeL0].webm has already been downloaded
```

yt-dlp は、保存しようとした名前のファイルがすでにあれば、ダウンロードを省く。**この判定はファイル名だけで行われる。** 抽出は毎回行われるので、サイトへのアクセスは発生する。再生リストを繰り返し取得するときにアクセスごと省くには、取得済みの動画の ID を記録する `--download-archive` を使う（[「`--download-archive`: 新しい動画だけを取る」](../playlist/archive.md)）。

上書きして取り直したいときは `--force-overwrites` を付ける。

## 途中で止まったとき

ダウンロード中のデータは `.part` で終わる名前のファイルに書かれる。通信が切れたり Ctrl+C で止めたりしても、同じコマンドをもう一度実行すれば、`.part` の続きから再開する。再開せずに最初から取り直すなら `--no-continue` を付ける。

## YouTube 以外のサイト

ほかのサイトでも使い方は変わらない。URL に合った extractor が選ばれ、行の先頭の名前が変わるだけである。次は Internet Archive の例で、`-F` を付けて形式の一覧だけを表示している。

```console
$ yt-dlp -F 'https://archive.org/details/BigBuckBunny_124'
[archive.org] Extracting URL: https://archive.org/details/BigBuckBunny_124
[archive.org] BigBuckBunny_124: Downloading webpage
[archive.org] BigBuckBunny_124: Downloading JSON metadata
[info] Available formats for BigBuckBunny_124:
ID EXT RESOLUTION |   FILESIZE PROTO | VCODEC  ACODEC  MORE INFO
-----------------------------------------------------------------
0  ogv 533x300    |   44.76MiB https | unknown unknown derivative
1  mp4 640x360    |   59.01MiB https | unknown unknown derivative
2  avi 1280x720   |  316.85MiB https | unknown unknown derivative
```

このサイトの形式は三つで、どれも映像と音声が一つになっている。YouTube の一覧はこれよりずっと長い。
