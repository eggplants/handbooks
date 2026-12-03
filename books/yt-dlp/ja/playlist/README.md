# 再生リストとチャンネル

再生リストの URL を渡すと、yt-dlp は中の動画をすべてダウンロードする。動画が 18 本ならそれでよい。しかし 500 本ある再生リストや、十年分の動画が並ぶチャンネルで同じことをすると、時間もディスクも足りなくなる。欲しいのは、たいてい「最初の数本」「この一か月の分」「前回から増えた分」のような一部である。

再生リストの動画はダウンロードされるまでにいくつかの関門を通る。どの関門で落とすかによって、サイトへのアクセスの回数が大きく変わる。

![再生リストの動画は、番号、アーカイブ、条件の順に絞られ、残ったものがダウンロードされる](../images/playlist-filter.svg)

1. 一覧の取得。再生リストのページから、動画の ID と題名の一覧を得る。動画ごとのページはまだ読まない。
2. 番号での絞り込み（`-I`）。一覧の何番目を取るかで絞る。
3. アーカイブとの照合（`--download-archive`）。取得済みとして記録された ID を外す。
4. 動画ごとの抽出。残った動画のページを一本ずつ読み、投稿日や形式の一覧を得る。
5. 条件での絞り込み（`--match-filters`、`--dateafter`）。抽出した情報で絞る。
6. ダウンロード。

2 と 3 は一覧だけで判定できるので、外れた動画にはアクセスしない。5 は、投稿日のように一覧にない情報を使う条件だと抽出のあとになり、外れる動画にも一本ずつアクセスする。大きな再生リストでは、できるだけ 2 と 3 で絞るのがよい。

## 再生リストを渡す

まず、何も絞らずに渡したときの出力を見ておく。`--flat-playlist` は 4 以降を行わないオプションで、一覧の取得までの動きが分かる。

```console
$ yt-dlp --flat-playlist 'https://www.youtube.com/playlist?list=PLav47HAVZMjnTFVZL-aImCQIC0uLZtNCz'
[youtube:tab] Extracting URL: https://www.youtube.com/playlist?list=PLav47HAVZMjnTFVZL-aImCQIC0uLZtNCz
[youtube:tab] PLav47HAVZMjnTFVZL-aImCQIC0uLZtNCz: Downloading webpage
[youtube:tab] PLav47HAVZMjnTFVZL-aImCQIC0uLZtNCz: Redownloading playlist API JSON with unavailable videos
[download] Downloading playlist: Blender Open Movies
[youtube:tab] PLav47HAVZMjnTFVZL-aImCQIC0uLZtNCz page 1: Downloading API JSON
[youtube:tab] Playlist Blender Open Movies: Downloading 18 items of 18
[download] Downloading item 1 of 18
[download] Downloading item 2 of 18
...
[download] Downloading item 18 of 18
[download] Finished downloading playlist: Blender Open Movies
```

`[youtube:tab]` は、YouTube の再生リストやチャンネルを読む extractor である。`--flat-playlist` を外すと、`Downloading item` の行のあとに、動画ごとの抽出とダウンロードの出力が続く。

再生リストの途中の動画でエラーが起きても、yt-dlp は止まらずに次の動画へ進む。非公開になった動画が混ざっていても、残りは取得できる。エラーで止めたいときは `--abort-on-error` を付ける。

## 動画と再生リストの両方を指す URL

YouTube で再生リストの中の動画を開くと、URL に `v=` と `list=` の両方が付く。**この URL を渡すと、yt-dlp は再生リスト全体を取得する。**

```console
$ yt-dlp --flat-playlist -I 1:2 --print '%(playlist_index)s %(title)s' 'https://www.youtube.com/watch?v=SkVqJ1SGeL0&list=PLav47HAVZMjnTFVZL-aImCQIC0uLZtNCz'
1 OVERGROWN - Blender Feature Film (Teaser)
2 SINGULARITY - Painterly Space Adventure
```

`v=` で指した動画ではなく、再生リストの先頭から処理されている。一本だけが欲しいときは `--no-playlist` を付ける。

```console
$ yt-dlp -s --no-playlist 'https://www.youtube.com/watch?v=SkVqJ1SGeL0&list=PLav47HAVZMjnTFVZL-aImCQIC0uLZtNCz'
[youtube:tab] Extracting URL: https://www.youtube.com/watch?v=SkVqJ1SGeL0&list=PLav47HAVZMjnTFVZL-aImCQIC0uLZtNCz
[youtube:tab] Downloading just the video SkVqJ1SGeL0 because of --no-playlist
[youtube] Extracting URL: https://www.youtube.com/watch?v=SkVqJ1SGeL0
...
[info] SkVqJ1SGeL0: Downloading 1 format(s): 399+251
```

ブラウザーのアドレスバーから URL を写すことが多いなら、設定ファイルに `--no-playlist` を書いておくと、うっかり再生リスト全体を取り始めることがなくなる。再生リストを取りたいときは、`--yes-playlist` で打ち消すか、`playlist?list=` の形の URL を渡す。

## チャンネルを渡す

チャンネルの URL も再生リストと同じように扱われる。ただし、YouTube のチャンネルには「動画」「ライブ」「ショート」のタブがあり、チャンネルの URL を渡すと、すべてのタブが対象になる。

```console
$ yt-dlp --flat-playlist -I 1:3 --print '%(playlist)s | %(title)s' 'https://www.youtube.com/@BlenderOfficial'
Blender - Videos | What's New in Blender 5.3! Official Overview
Blender - Videos | Making of: The Blender Open Movies Exhibition
Blender - Videos | Blender Education Community Meeting — BCON26
Blender - Live | PAINT features + Bye 2026! | Blender Today LIVE #294
Blender - Live | Grease Pencil + Performance | Blender Today LIVE #293
Blender - Live | TOUCH your Blender 👀 Blender Today LIVE #292
Blender - Shorts | Participate in Blender Fundraiser for 2027
Blender - Shorts | Default Cube: the Interview
Blender - Shorts | Blender on Android - #BCON26 Demo
```

`-I 1:3` で三本に絞ったつもりが、九本出ている。タブがそれぞれ一つの再生リストとして扱われ、`-I` がタブごとに働くからである。特定のタブだけが欲しいときは、URL の末尾に `/videos`、`/streams`、`/shorts` を付けて、タブの URL を渡す。

```console
$ yt-dlp --flat-playlist -I 1:3 --print '%(playlist)s | %(title)s' 'https://www.youtube.com/@BlenderOfficial/videos'
Blender - Videos | What's New in Blender 5.3! Official Overview
Blender - Videos | Making of: The Blender Open Movies Exhibition
Blender - Videos | Blender Education Community Meeting — BCON26
```

## 検索の結果を渡す

URL の代わりに `ytsearch3:検索語` のように書くと、YouTube の検索結果の上位三本が再生リストとして扱われる。

```console
$ yt-dlp --flat-playlist --print '%(id)s %(title)s' 'ytsearch3:blender open movie'
WhWc3b3KhnY Spring - Blender Open Movie
UXqq0ZvbOnk CHARGE - Blender Open Movie
_cMxraX_5RE Sprite Fright - Blender Open Movie
```

検索の結果は日によって変わる。こうした検索用の接頭辞を持つ extractor は、`--extractor-descriptions` の出力から探せる。
