# `yt-dlp` とはなにか

yt-dlp は動画サイトのページの URL から動画や音声をダウンロードするコマンドラインツールである。[yt-dlp/yt-dlp](https://github.com/yt-dlp/yt-dlp) で開発されていて、Python で書かれている。ライセンスは Unlicense で、ソースコードはパブリックドメインに置かれている。

名前のとおり、youtube-dl から分かれたプロジェクトである。youtube-dl のフォークだった youtube-dlc をもとに始まり、形式の並べ替え、SponsorBlock との連携、ブラウザーの Cookie の読み込みなど、多くの機能が足された。youtube-dl との違いは[「youtube-dl から移る人へ」](../appendix/youtube-dl.md)にまとめた。

## URL を渡すと、ファイルになる

使い方の中心は一つで、URL を引数に渡す。

```console
$ yt-dlp 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
...
[info] SkVqJ1SGeL0: Downloading 1 format(s): 399+251
[download] Destination: Caminandes 3： Llamigos [SkVqJ1SGeL0].f399.mp4
[download] 100% of   22.86MiB in 00:00:00 at 27.57MiB/s
[download] Destination: Caminandes 3： Llamigos [SkVqJ1SGeL0].f251.webm
[download] 100% of    2.36MiB in 00:00:00 at 22.72MiB/s
[Merger] Merging formats into "Caminandes 3： Llamigos [SkVqJ1SGeL0].webm"
...
$ ls
Caminandes 3： Llamigos [SkVqJ1SGeL0].webm
```

カレントディレクトリに、題名と動画の ID を名前にしたファイルができる。映像と音声を別々に取得して一つにまとめる、という手間のかかる部分は yt-dlp が済ませている。この出力の読み方は[「URL を渡してダウンロードする」](../basics/download.md)で説明する。

## 対応しているサイト

yt-dlp はサイトごとに extractor を持っている。対応している extractor の名前は `--list-extractors` で一覧できる。

```console
$ yt-dlp --list-extractors | wc -l
1751
$ yt-dlp --list-extractors | grep -i -m5 nico
niconico
niconico:channel
niconico:history
niconico:live
niconico:playlist
```

一つのサイトに、動画、チャンネル、再生リストといった URL の種類ごとの extractor があるので、数はサイトの数より多い。どの extractor にも当てはまらない URL は、`generic` という汎用の extractor が受け取り、ページに埋め込まれた動画や、動画ファイルそのものへのリンクを探す。

```console
$ yt-dlp 'https://example.com/'
[generic] Extracting URL: https://example.com/
[generic] example: Downloading webpage
WARNING: [generic] Falling back on generic information extractor
[generic] example: Extracting information
ERROR: Unsupported URL: https://example.com/
```

動画が見つからなければ `Unsupported URL` のエラーになる。URL が対応しているかを前もって判定するコマンドはないので、実際に渡してみるのがいちばん早い。ダウンロードせずに確かめる方法は[「`-s` / `--skip-download`: ダウンロードせずに確かめる」](../print/simulate.md)にある。

## サイトの変更と更新

動画サイトはページの作りを予告なく変える。昨日まで動いていたコマンドが今日は失敗する、ということが yt-dlp では珍しくない。その大半は yt-dlp の側の更新で直るので、うまくいかなくなったら、まず yt-dlp を新しくする。更新の方法は[「`yt-dlp` の導入」](install.md)で説明する。
