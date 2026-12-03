# 動作環境

yt-dlp そのものは Python があれば動く。ただし、YouTube の高画質な動画を取るには、yt-dlp のほかに二つのプログラムが要る。映像と音声をまとめる ffmpeg と、YouTube の出す JavaScript を実行するランタイムである。この二つがなくても yt-dlp は動くが、取れる形式が限られる。

## OS と Python

リリースページでは、次の環境向けの実行ファイルが配られている。

| OS | CPU | 条件 |
|---|---|---|
| Windows | x64、x86、ARM64 | Windows 10 以降 |
| macOS | Intel、Apple シリコン（ユニバーサルバイナリ） | macOS 10.15 以降 |
| Linux | x86_64、aarch64 | glibc 2.17 以降、または musl 1.2 以降 |
| Linux | armv7l | glibc 2.31 以降 |

これらは Python を同梱しているので、Python を別に入れる必要はない。

pip などで入れる場合と、Linux や BSD 向けの `yt-dlp` という名前のファイル（Python のソースを一つにまとめたもの）を使う場合は、Python 3.11 以降が必要になる。CPython と PyPy に対応している。

## `ffmpeg` と `ffprobe`

YouTube のように、高画質の映像と音声を別々の形式で配るサイトがある。yt-dlp はこの二つを取得したあと、ffmpeg で一つのファイルにまとめる。ffmpeg がなければまとめられないので、映像と音声が最初から一つになっている形式（多くは低い画質）しか選べない。

ffmpeg が見つからない状態を `--ffmpeg-location` で再現すると、次のようになる。`-s` はダウンロードをせずに、選ばれる形式だけを表示するオプションである。

```console
$ yt-dlp --ffmpeg-location /nonexistent -s 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
...
WARNING: ffmpeg-location /nonexistent does not exist! Continuing without ffmpeg
WARNING: ffmpeg not found. The downloaded format may not be the best available. Installing ffmpeg is strongly recommended: https://github.com/yt-dlp/yt-dlp#dependencies
[info] SkVqJ1SGeL0: Downloading 1 format(s): 18
```

ffmpeg があれば 1080p の `399+251` が選ばれる動画で、360p の `18` が選ばれた。

音声の取り出し、字幕やサムネイルの埋め込み、動画の一部の切り出しといった後処理にも ffmpeg を使う。ffprobe は ffmpeg に付属するコマンドで、ファイルのコーデックを調べるのに使われる。

必要なのは `ffmpeg` というコマンドである。PyPI にある同名の Python パッケージではない。OS のパッケージマネージャーで入れるか、yt-dlp のプロジェクトが配っているビルド（[yt-dlp/FFmpeg-Builds](https://github.com/yt-dlp/FFmpeg-Builds)）を使う。

## JavaScript ランタイムと `yt-dlp-ejs`

YouTube は、動画のデータの URL を得るために JavaScript の計算を解くことを求める。yt-dlp はこの計算を外部の JavaScript ランタイムに任せる。対応しているランタイムは次の四つである。

| ランタイム | 必要なバージョン | 有効にする方法 |
|---|---|---|
| Deno | 2.3.0 以降 | 何もしなくてよい |
| Node.js | 22.0.0 以降 | `--js-runtimes node` |
| QuickJS | 2023-12-9 以降。QuickJS-NG はすべて | `--js-runtimes quickjs` |
| Bun | 1.2.11 から 1.3.14 まで | `--js-runtimes bun` |

既定で使われるのは Deno だけである。Node.js などが入っていても、オプションで有効にしなければ使われない。Bun への対応は非推奨になっていて、1.3.14 より新しいバージョンは使えない。

計算を解くスクリプトは `yt-dlp-ejs` という別のパッケージに入っている。公式の実行ファイルには同梱されている。pip で入れる場合は、`yt-dlp[default]` と指定すれば一緒に入る。

ランタイムがないときに何が起きるかと、Deno 以外を使う方法は[「YouTube からダウンロードする」](../youtube/README.md)で説明する。YouTube を使わないなら、ランタイムは要らない。

## そのほかの依存

残りは特定の機能を使うときにだけ要るものである。公式の実行ファイルには、Python のパッケージのものがあらかじめ入っている。

| 名前 | 使われる場面 |
|---|---|
| certifi | HTTPS の証明書の検証に、Mozilla のルート証明書を使う |
| brotli | Brotli で圧縮された応答を受け取る |
| requests | HTTPS のプロキシと、接続の使い回し |
| websockets | WebSocket で配信される動画 |
| curl_cffi | ブラウザーの通信の特徴をまねる（`--impersonate`） |
| mutagen | サムネイルの埋め込み（`--embed-thumbnail`） |
| pycryptodomex | AES-128 で暗号化された HLS の復号 |
| AtomicParsley | mutagen と ffmpeg でできないときの、`mp4` や `m4a` へのサムネイルの埋め込み |
| secretstorage | Linux で、Chromium 系のブラウザーの Cookie を GNOME キーリングを使って復号する |

どれが使える状態かは、`-v` を付けたときの出力の先頭で分かる（[「`-v`: うまくいかないときに調べる」](../network/debug.md)）。足りない依存が必要になると、yt-dlp はその場で警告を出す。
