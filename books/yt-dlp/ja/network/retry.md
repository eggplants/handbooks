# `-R` / `-N` / `--downloader`: 再試行と並列ダウンロード

数 GB の動画の 90% まで進んだところで通信が切れる。yt-dlp は既定で 10 回まで試し直し、途中まで取得したデータは捨てずに続きから再開する。たいていの一時的な不調は、何もしなくても乗り越えられる。オプションが要るのは、回線が不安定で既定の回数では足りないときと、逆に、だめなものは早く諦めさせたいときである。

## 再試行のようす

サーバーが一時的にエラーを返すと、yt-dlp は次のように試し直す。この例は、最初の二回の要求に 503 を返すように作った、手元のサーバーが相手である。

```console
$ yt-dlp --retry-sleep 2 -o flaky.mp4 'http://localhost:8000/flaky/clip.mp4'
[generic] Extracting URL: http://localhost:8000/flaky/clip.mp4
[generic] clip: Downloading webpage
[info] clip: Downloading 1 format(s): mp4
[download] Got error: HTTP Error 503: Service Unavailable. Retrying (1/10)...
Sleeping 2.00 seconds ...
[download] Got error: HTTP Error 503: Service Unavailable. Retrying (2/10)...
Sleeping 2.00 seconds ...
[download] Destination: flaky.mp4
[download] 100% of   70.83KiB in 00:00:04 at 17.65KiB/s
```

`Retrying (1/10)` の `10` が再試行の上限である。三回目の要求で成功し、ダウンロードが終わった。

## `-R`: 再試行の回数

再試行には四つの種類があり、それぞれに上限がある。

| オプション | 対象 | 既定 |
|---|---|---|
| `-R`、`--retries` | ダウンロード中の HTTP のエラー | 10 |
| `--fragment-retries` | 断片に分かれた動画（HLS、DASH）の、断片の一つ一つ | 10 |
| `--extractor-retries` | 抽出のあいだの、既知の一時的なエラー | 3 |
| `--file-access-retries` | ファイルの書き込みや移動のエラー | 3 |

値には回数のほかに `infinite` を書ける。不安定な回線で夜のあいだに取り切りたいときは、`-R infinite --fragment-retries infinite` とする。

[「通信の調整と不調の調べ方」](README.md)の、プロキシにつながらない例で `Retrying (1/3)` と出ていたのは、抽出のあいだの接続の再試行である。

## `--retry-sleep`: 再試行の間隔

既定では、再試行は間を置かずに行われる。サーバーが混んでいるときは、すぐに試し直しても同じ結果になりやすい。`--retry-sleep` で、再試行の前に待つ時間を決める。

| 書き方 | 待つ時間 |
|---|---|
| `5` | 毎回 5 秒 |
| `linear=1:10:2` | 1 秒から始めて、2 秒ずつ増やす。10 秒が上限 |
| `exp=1:60` | 1 秒から始めて、毎回 2 倍にする。60 秒が上限 |

値の先頭に種類を付けると、その種類の再試行だけに適用される。種類は `http`（既定）、`fragment`、`file_access`、`extractor` である。

```console
$ yt-dlp --retry-sleep exp=1:60 --retry-sleep fragment:linear=1:10 URL
```

## 断片が取れないとき

HLS や DASH の動画は数秒ごとの断片に分かれている。再試行しても取れない断片があると、yt-dlp は既定でその断片を飛ばして続ける。できた動画は、その数秒が欠ける。

欠けた動画を残したくないときは、`--abort-on-unavailable-fragments` を付ける。取れない断片があった時点で、その動画のダウンロードがエラーで止まる。

## 途中から再開する

ダウンロード中のデータは `.part` で終わるファイルに書かれ、次の実行で続きから再開される。断片に分かれた動画では、どの断片まで取得したかが `.ytdl` で終わるファイルに記録される。

| オプション | 動き |
|---|---|
| `-c`、`--continue` | 既定。途中から再開する |
| `--no-continue` | 途中のデータを捨てて、最初から取り直す |
| `--no-part` | `.part` を使わず、最終的な名前のファイルに直接書く |

`--no-part` を使うと、ダウンロード中のファイルを別のプレーヤーで開ける。そのかわり、失敗して途中で終わったファイルが、完成したファイルと同じ名前で残る。

## `-N`: 断片を並列に取得する

断片に分かれた動画では、既定で断片を一つずつ順に取得する。`-N`（`--concurrent-fragments`）で、同時に取得する断片の数を増やせる。

```console
$ yt-dlp -f 230 -N 4 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
...
[info] SkVqJ1SGeL0: Downloading 1 format(s): 230
[hlsnative] Downloading m3u8 manifest
[hlsnative] Total fragments: 29
[download] Destination: Caminandes 3： Llamigos [SkVqJ1SGeL0].mp4
[download] 100% of    4.61MiB in 00:00:00 at 9.51MiB/s
[FixupM3u8] Fixing MPEG-TS in MP4 container of "Caminandes 3： Llamigos [SkVqJ1SGeL0].mp4"
```

形式 `230` は HLS で、29 の断片に分かれている。それを四つずつ同時に取得した。最後の `[FixupM3u8]` は HLS の断片をつないだファイルを、ふつうの `mp4` の形に直す後処理である。

`-N` が働くのは、断片に分かれた形式だけである。`-F` の表で `PROTO` が `https` の形式は一つのファイルなので、`-N` を付けても変わらない。長い配信の録画のように、断片が数千ある動画では、`-N` で大きく速くなる。値を大きくしすぎると、サイトに拒まれやすくなる。

## `--downloader`: 外部のダウンローダーを使う

yt-dlp はダウンロードの部分を外部のプログラムに任せられる。対応しているのは `aria2c`、`axel`、`curl`、`ffmpeg`、`httpie`、`wget` である。

```console
$ yt-dlp --downloader aria2c URL
$ yt-dlp --downloader aria2c --downloader 'dash,m3u8:native' URL
```

二つめのように、値の先頭にプロトコルを書くと、そのプロトコルだけに適用される。この例は、一つのファイルの形式は aria2c に、HLS と DASH は yt-dlp 自身のダウンローダー（`native`）に任せる。プロトコルは `http`、`ftp`、`m3u8`、`dash`、`rtmp` である。

外部のダウンローダーへの引数は `--downloader-args` で渡す（`--downloader-args 'aria2c:-x 8'`）。

aria2c は一つのファイルを複数の接続に分けて取得できるので、接続ごとに速度を制限するサーバーで速くなる。ただし、yt-dlp 自身のダウンローダーは、サイトごとの事情（断片の大きさの制限や、URL の期限）を踏まえて動く。外部のダウンローダーに替えると、それが失われる。YouTube では、既定のままがいちばん安定している。
