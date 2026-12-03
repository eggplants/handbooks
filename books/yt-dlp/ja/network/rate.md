# `-r` / `--sleep-interval`: 速度と間隔を抑える

yt-dlp は、何も指定しなければ回線の許すかぎりの速さで、休みなく取得を続ける。一本の動画ならそれでよい。数百本の再生リストを同じ調子で取ると、家族の通信を圧迫し、サイトからは機械的な大量取得と見なされて拒まれる。抑えるものは二つある。データを取得する速さと、要求と要求のあいだの間隔である。

## `-r`: ダウンロードの速度を制限する

`-r`（`--limit-rate`）は、ダウンロードの速度の上限を決める。値は 1 秒あたりのバイト数で、`K` や `M` の単位を付けられる。

```console
$ yt-dlp -f 18 -r 2M 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
...
[info] SkVqJ1SGeL0: Downloading 1 format(s): 18
[download] Destination: Caminandes 3： Llamigos [SkVqJ1SGeL0].mp4
[download] 100% of    6.41MiB in 00:00:03 at 1.90MiB/s
```

制限がなければ 1 秒もかからない 6.41 MiB のダウンロードに、3 秒かかっている。単位はバイトなので、`2M` は 16 Mbps にあたる。

`-r` が抑えるのは回線の使い方であって、サイトへの要求の回数は変わらない。サイトに拒まれるのを避けたいときは、次の間隔のほうを使う。

## `--sleep-interval`: ダウンロードの前に待つ

`--sleep-interval` は、動画のダウンロードを始める前に、指定した秒数だけ待つ。`--max-sleep-interval` を一緒に付けると、二つの値のあいだのランダムな秒数になる。

```console
$ yt-dlp -f 18 --sleep-interval 3 --max-sleep-interval 6 -I 11,14 'https://www.youtube.com/playlist?list=PLav47HAVZMjnTFVZL-aImCQIC0uLZtNCz'
...
[download] Downloading item 1 of 2
...
[download] Sleeping 5.43 seconds ...
...
[download] 100% of    6.41MiB in 00:00:00 at 29.17MiB/s
[download] Downloading item 2 of 2
...
[download] Sleeping 3.57 seconds ...
...
[download] 100% of    8.41MiB in 00:00:01 at 5.16MiB/s
```

動画ごとに 5.43 秒、3.57 秒と、違う長さで待っている。一定の間隔より、ばらつきのあるほうが機械的に見えにくい。

待つ場所は三つあり、それぞれ別のオプションで決める。

| オプション | 待つ場所 |
|---|---|
| `--sleep-requests 秒` | 抽出のあいだの、要求の一つ一つの前 |
| `--sleep-interval 秒` | 動画のダウンロードの前 |
| `--sleep-subtitles 秒` | 字幕のダウンロードの前 |

一本の動画の抽出には、ページの取得、API の呼び出しなど、数回の要求がある。`--sleep-requests` はその一つ一つの前に待つので、小さな値でも、全体では待ち時間が長くなる。再生リストの一覧を何ページも読むときにも働く。

## `-t sleep`: まとめて指定する

三つをまとめて指定するプリセットが `-t sleep` である。

```text
--sleep-subtitles 5 --sleep-requests 0.75 --sleep-interval 10 --max-sleep-interval 20
```

動画ごとに 10 秒から 20 秒待つので、100 本の再生リストなら、待ち時間だけで 25 分ほど増える。yt-dlp の wiki は、YouTube で回数の制限にかかったときに、5 秒から 10 秒ほどの間隔を入れることを勧めている。大きな再生リストやチャンネルを取るときは、最初から `-t sleep` を付けておくのが無難である。

```console
$ yt-dlp -t sleep --download-archive archive.txt URL
```

## サイトが求める待ち時間

`--sleep-interval` を付けていなくても、次のような行が出ることがある。

```text
[download] Sleeping 4.00 seconds as required by the site...
```

これは yt-dlp の設定による待ち時間ではない。YouTube が、形式の URL が使えるようになる時刻を指定していて、yt-dlp がその時刻まで待っている。この待ち時間は省けない。

## 遅すぎるとき

サイトの側がわざと速度を落とすことがある。`--throttled-rate` に下限の速度を渡すと、速度がそれを下回ったときに、yt-dlp は速度を落とされたと判断して、動画の情報を取得し直す。

```console
$ yt-dlp --throttled-rate 100K URL
```

`--http-chunk-size` は、ファイルを指定した大きさの断片に分けて要求する。一つの長い接続の速度を落とすサーバーで、改善することがある。YouTube では 10 MB を超える大きさで要求すると速度を落とされるので、yt-dlp は既定で断片に分けている。
