# `-v`: うまくいかないときに調べる

エラーが出た。メッセージは英語で一行、何が悪いのかよく分からない。そこで検索を始める前に、yt-dlp に詳しいログを出させる。`-v`（`--verbose`）を付けると、yt-dlp は自分の環境と、していることの細部をすべて表示する。原因の多くは、その先頭の十行ほどに現れている。

## 先頭の 11 行を読む

```console
$ yt-dlp -v -s 'https://www.youtube.com/watch?v=SkVqJ1SGeL0' 2>&1 | head -11
[debug] Command-line config: ['-v', '-s', 'https://www.youtube.com/watch?v=SkVqJ1SGeL0']
[debug] Encodings: locale utf-8, fs utf-8, pref utf-8, out utf-8 (No ANSI), error utf-8 (No ANSI), screen utf-8 (No ANSI)
[debug] yt-dlp version stable@2026.11.23 from yt-dlp/yt-dlp [696c0673e]
[debug] Lazy loading extractors is disabled
[debug] Python 3.15.2 (CPython x86_64 64bit) - Linux-7.3.0-11-generic-x86_64-with-glibc2.44 (OpenSSL 3.5.9 29 Sep 2026, glibc 2.44)
[debug] exe versions: ffmpeg 8.1.2 (setts), ffprobe 8.1.2
[debug] Optional libraries: Cryptodome-3.24.2, brotli-1.2.1, certifi-2026.11.20, curl_cffi-0.17.0, mutagen-1.48.1, requests-2.34.2, sqlite3-3.53.1, urllib3-2.8.0, websockets-17.4, yt_dlp_ejs-0.8.0
[debug] JS runtimes: deno-2.9.8
[debug] Proxy map: {}
[debug] Request Handlers: urllib, requests, websockets, curl_cffi
[debug] Plugin directories: none
```

一行ずつ、確かめることがある。

| 行 | 確かめること |
|---|---|
| `Command-line config` | シェルを通ったあとの引数。引用符の付け忘れで URL が切れていないか |
| `User config` など | 設定ファイルが読まれていれば、ここに並ぶ。思わぬオプションが入っていないか |
| `yt-dlp version` | バージョンとチャンネル。古くないか |
| `exe versions` | ffmpeg と ffprobe が見つかっているか。見つからなければ `none` になる |
| `Optional libraries` | 依存がどれだけ入っているか |
| `JS runtimes` | JavaScript ランタイムが見つかっているか |
| `Proxy map` | 環境変数から拾ったプロキシ。意図しないプロキシを通っていないか |
| `Plugin directories` | プラグインが読み込まれていないか |

「形式が 360p しか出ない」という症状なら `exe versions` と `JS runtimes` を、「設定したはずなのに反映されない」なら設定の行を、まず見る。

## よくあるエラー

| メッセージ | 原因と対処 |
|---|---|
| `Unsupported URL` | 対応する extractor がなく、汎用の extractor も動画を見つけられなかった。URL が動画のページのものかを確かめる |
| `Requested format is not available` | `-f` の条件に合う形式がない。`-F` で一覧を見る。`/b` のような広い候補を足す |
| `Video unavailable`、`This video is unavailable` | 削除、非公開、地域の制限など。ブラウザーで見られるかを確かめる |
| `Sign in to confirm ...` | ログインか、ロボットでないことの確認が求められている。Cookie を渡す |
| `HTTP Error 403: Forbidden` | サイトに拒まれた。yt-dlp を更新する。直らなければ、`--impersonate` や Cookie を試す |
| `HTTP Error 429: Too Many Requests` | 回数の制限にかかった。時間をおき、待ち時間を入れる |
| `ffmpeg not found`、`ffprobe and ffmpeg not found` | ffmpeg が PATH にない。入れるか、`--ffmpeg-location` で場所を渡す |
| `File name too long` | 題名が長い。出力テンプレートで `%(title).100B` のように切り詰める |

どのエラーでも、最初に試すのは yt-dlp の更新である。サイトの変更が原因なら、すでに直っていることが多い。

## 通信の中身を見る

`-v` で足りないときは、さらに細かく見られる。

| オプション | 表示するもの |
|---|---|
| `--print-traffic` | 送受信した HTTP のヘッダー |
| `--write-pages` | 取得したページを、カレントディレクトリにファイルとして保存する |
| `--dump-pages` | 取得したページを、base64 で画面に出す |

**これらの出力には、Cookie や、アクセスもとの IP アドレスを含む URL がそのまま入る。** 人に見せる前に、中身を確かめる。`-v` だけの出力では、ID とパスワードは伏せられて表示されるが、URL はそのまま出る。

## キャッシュを消す

yt-dlp は YouTube のプレーヤーの解析結果などを `~/.cache/yt-dlp` に保存している。更新したのに古い失敗が続くときは、キャッシュを消してみる。

```console
$ yt-dlp --rm-cache-dir
```

置き場所は `--cache-dir` で変えられ、`--no-cache-dir` でキャッシュを使わなくできる。

## 不具合を報告する前に

yt-dlp の不具合は [GitHub の Issues](https://github.com/yt-dlp/yt-dlp/issues) で受け付けられている。報告のひな形は次のことを済ませているかを尋ねる。

1. `nightly` か `master` の最新版で再現する（[「`yt-dlp` の導入」](../intro/install.md)）。
2. 同じ報告がすでにないかを探す。サイトの変更による不具合は、数時間のうちに誰かが報告していることが多い。
3. `-vU` を付けて実行した出力の全体を貼る。`-U` を付けるのは、最新版かどうかの確認の結果をログに残すためである。

出力を貼る前に、URL に含まれる個人的な情報（限定公開の動画の ID など）と、`--print-traffic` を付けていたなら Cookie を取り除く。
