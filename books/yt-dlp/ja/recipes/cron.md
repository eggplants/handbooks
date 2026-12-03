# チャンネルの新着を定期的に取る

追いかけているチャンネルがいくつかある。新しい動画が出るたびに URL を写して yt-dlp を実行するのは面倒なので、決まった時刻に自動で確かめて、増えた分だけを取ってほしい。yt-dlp には常駐して見張る機能がないので、OS のスケジューラー（cron や systemd のタイマー）から、同じコマンドを繰り返し実行する。

繰り返し実行しても同じ動画を取り直さず、サイトへのアクセスも最小限にする。そのための部品は、ここまでの章に出そろっている。

## 設定ファイルにまとめる

オプションが多いので、専用の設定ファイルにまとめる。

```sh
# ~/conf/subscriptions.conf に書く

# 取得済みの動画を記録して、次から飛ばす
--download-archive ~/Videos/subscriptions/archive.txt

# 記録済みの動画が出たら、そのチャンネルの残りは見ない
--break-on-existing
--break-per-input
--lazy-playlist

# サイトに負担を掛けない
-t sleep

# 保存先と名前
-P ~/Videos/subscriptions
-o "%(channel)s/%(upload_date)s %(title)s [%(id)s].%(ext)s"

# 720p まで、字幕とタグを埋め込む
-S res:720
--embed-subs --sub-langs "ja,en"
--embed-metadata

# 配信中と配信予定のものは飛ばす
--match-filters "!is_live & live_status!=is_upcoming"
```

チャンネルの URL は別のファイルに一行ずつ書く。

```sh
# ~/conf/subscriptions.txt に書く
https://www.youtube.com/@BlenderOfficial/videos
https://www.youtube.com/@BlenderStudio/videos
```

URL の末尾を `/videos` にして、「動画」のタブだけを対象にしている。チャンネルの URL のままだと、ショート動画とライブ配信の録画も対象になる（[「再生リストとチャンネル」](../playlist/README.md)）。

実行は短いシェルスクリプトにまとめる。

```sh
#!/bin/sh
# ~/bin/subscriptions.sh に書く

# 一か月より古い動画が出たら、そのチャンネルの残りは見ない
since=$(date -d '1 month ago' +%Y%m%d)

exec yt-dlp --ignore-config \
    --config-locations ~/conf/subscriptions.conf \
    --break-match-filters "upload_date>=$since" \
    -a ~/conf/subscriptions.txt "$@"
```

`--ignore-config` を付けて、ふだんの設定ファイルが混ざらないようにしている。末尾の `"$@"` はスクリプトに渡した引数をそのまま yt-dlp に渡す。`-s` を渡せば、ダウンロードせずに動きを確かめられる。

```console
$ ~/bin/subscriptions.sh -s
[youtube:tab] Extracting URL: https://www.youtube.com/@BlenderOfficial/videos
...
[download] Downloading playlist: Blender - Videos
...
[info] pvUy69I_Xuk: Downloading 1 format(s): 398+251
...
[info] Encountered a video that did not match filter, stopping due to --break-match-filter
...
[download] Downloading playlist: Blender Studio - Videos
...
[info] yTQJ8duzcH0: Downloading 1 format(s): 398+251
...
[info] cQCznrRC9L0: Downloading 1 format(s): 398+251
...
[info] Encountered a video that did not match filter, stopping due to --break-match-filter
```

一つめのチャンネルでは 1 本、二つめでは 2 本がこの一か月の動画として選ばれた。どちらのチャンネルも、古い動画が出たところで打ち切られている。

## 日付をシェルで作る理由

一か月前の日付を `date` コマンドで作っているのは、`--match-filters` と `--break-match-filters` が、`today-1month` のような相対的な日付を理解しないからである。**`upload_date>=today-1month` と書くと、エラーにはならず、すべての動画が条件に合わないと判定される。** 相対的な日付を書けるのは、`--dateafter` などの日付専用のオプションだけである。

`date -d` は GNU の `date` の書き方である。macOS では `date -v-1m +%Y%m%d` と書く。

設定ファイルはシェルを通さないので、`$(...)` を書けない。日付の部分だけを、スクリプトからコマンドラインで渡している。

## 打ち切りの組み合わせ

この設定の要は、チャンネルの一覧を最後まで読まないことにある。「動画」のタブは新しい順に並んでいるので、次のどちらかの動画が出たら、その先は見なくてよい。

- 記録済みの動画（`--break-on-existing`）。前回までに取得した動画である。
- 一か月より古い動画（`--break-match-filters`）。最初の実行で、過去の動画をさかのぼらないための歯止めになる。

`--break-per-input` がないと、一つめのチャンネルで打ち切った時点で、yt-dlp の実行そのものが終わってしまう。これを付けると、打ち切りがチャンネルごとになり、次の URL へ進む。

`--lazy-playlist` は、一覧を先頭から少しずつ読ませる。数千本あるチャンネルでも、先頭の数本を見たところで打ち切れる。

**`--break-on-existing` は、前回の実行が途中で失敗していると、取りこぼしを起こす。** 新しい三本のうち一本目だけを取得したところで止まると、次の実行では、その一本目が記録済みなので、すぐに打ち切られる。残りの二本は取得されない。確実さを優先するなら、`--break-on-existing` を外す。記録済みの動画は抽出なしで飛ばされるので、外しても遅くなるのは一覧を読む時間の分だけである。

## 定期的に実行する

cron で、毎日午前 4 時に実行する例を挙げる。

```text
PATH=/home/alice/.local/bin:/usr/local/bin:/usr/bin:/bin
0 4 * * * /home/alice/bin/subscriptions.sh >> /home/alice/Videos/subscriptions/yt-dlp.log 2>&1
```

cron から実行されるコマンドは、ふだんのシェルより短い PATH で動く。yt-dlp、ffmpeg、Deno のあるディレクトリを `PATH=` の行に並べて、見つかるようにしておく。見つからないと、360p しか取れなかったり、警告だけが記録されたりする。最初の数日はログを見て確かめる。

crontab の行の中では `%` が特別な意味を持つ。出力テンプレートや `date` の書式を crontab に直接書くと壊れるので、この例のように、スクリプトにまとめて呼ぶのがよい。

`--break-per-input` を付けているので、打ち切りで終わっても終了コードは 0 になる。付けていないときは 101 になる。

## 取り始める前に記録だけを作る

日付で区切る代わりに、いまある動画をすべて「取得済み」として記録しておく方法もある。

```console
$ yt-dlp -s --flat-playlist --force-write-archive --download-archive ~/Videos/subscriptions/archive.txt -a ~/conf/subscriptions.txt
```

何もダウンロードせずに、チャンネルの動画の ID がすべて記録される。以後は、この時点より新しい動画だけが取得される。

## `yt-dlp` そのものを更新する

定期的に動かす仕組みでは、yt-dlp が古くなって失敗するようになっても、気づきにくい。公式の実行ファイルを使っているなら、同じスケジューラーで `yt-dlp -U` も実行しておく。

```text
30 3 * * 1 /home/alice/.local/bin/yt-dlp -U >> /home/alice/Videos/subscriptions/yt-dlp.log 2>&1
```
