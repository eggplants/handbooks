# 通信の調整と不調の調べ方

yt-dlp の失敗の大半は、yt-dlp の中ではなく、サイトとのあいだの通信で起きる。プロキシを通さないと外に出られない。サイトがブラウザー以外からの接続を拒む。続けて取得していたら拒まれるようになった。途中で通信が切れた。

## `--proxy`: プロキシを通す

`--proxy` に URL を渡すと、すべての通信がそのプロキシを通る。HTTP、HTTPS、SOCKS のプロキシに対応している。

```console
$ yt-dlp --proxy http://proxy.example.com:3128 URL
$ yt-dlp --proxy socks5://127.0.0.1:1080 URL
```

SOCKS を使うときは、`socks5://` のようにスキームを書く。認証が要るなら `socks5://ユーザー:パスワード@ホスト:ポート/` の形にする。

`--proxy` を付けなければ、環境変数の `HTTP_PROXY`、`HTTPS_PROXY`、`ALL_PROXY` が使われる。環境変数でプロキシが設定されている環境で、yt-dlp だけ直接つなぎたいときは、空の文字列を渡す（`--proxy ""`）。

プロキシにつながらないと、yt-dlp は何度か試したあとでエラーになる。

```console
$ yt-dlp --proxy socks5://127.0.0.1:9 -s 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
[youtube] Extracting URL: https://www.youtube.com/watch?v=SkVqJ1SGeL0
[youtube] SkVqJ1SGeL0: Downloading webpage
WARNING: [youtube] SocksHTTPSConnection(host='www.youtube.com', port=443): Failed to establish a new connection: [Errno 111] Connection refused. Retrying (1/3)...
...
ERROR: [youtube] SkVqJ1SGeL0: Unable to download API page: SocksHTTPSConnection(host='www.youtube.com', port=443): Failed to establish a new connection: [Errno 111] Connection refused (caused by TransportError("SocksHTTPSConnection(host='www.youtube.com', port=443): Failed to establish a new connection: [Errno 111] Connection refused"))
```

エラーの文面に `Socks` や `Proxy` という語があれば、サイトではなくプロキシとの接続で失敗している。

## 地域の制限

国や地域によって見られる動画が違うサイトがある。関わるオプションは二つある。

`--geo-verification-proxy` は、地域の確認にだけ使うプロキシを指定する。一部のサイトは、動画のページを取得するときにだけ接続もとの地域を確かめ、動画のデータは別のサーバーから制限なく配る。そうしたサイトでは、ページの取得だけを目的の国のプロキシに通し、データは直接取得できる。

`--xff` は、`X-Forwarded-For` という HTTP ヘッダーに、指定した国の IP アドレスを入れて送る。値は国コード（`JP`、`US` など）か、CIDR 形式の IP アドレスの範囲である。このヘッダーを信用するサイトでだけ働く。既定の `default` では、働くと分かっているサイトでだけ自動で使われる。

どちらも、すべてのサイトに使える方法ではない。地域の制限を越えてよいかは、サイトの利用規約と、その地域の法律による。

## `-4` / `-6`: IP のバージョンを決める

`-4`（`--force-ipv4`）は IPv4 だけで、`-6`（`--force-ipv6`）は IPv6 だけで接続する。IPv6 の経路に問題がある回線で、接続が遅かったり失敗したりするときに、`-4` で改善することがある。サイトが IPv6 のアドレス帯をまとめて制限しているときにも試せる。

複数の IP アドレスを持つマシンでは、`--source-address` で、接続もとに使うアドレスを指定できる。

## `--impersonate`: ブラウザーの通信をまねる

サイトによっては、接続の最初に交わされる TLS のやり取りの特徴から、相手がブラウザーかどうかを見分ける。yt-dlp の通信は Python のライブラリの特徴を持っているので、こうしたサイトでは `HTTP Error 403` で拒まれる。Cookie や User-Agent を合わせても通らない。

`--impersonate` は、通信の特徴をブラウザーのものに似せる。`curl_cffi` という依存が必要で、公式の実行ファイルの多くには入っている。pip では `yt-dlp[default,curl-cffi]` で入る。

まねられる対象は `--list-impersonate-targets` で一覧できる。

```console
$ yt-dlp --list-impersonate-targets
[info] Available impersonate targets
Client          OS           Source
--------------------------------------
Chrome-133      Macos-15     curl_cffi
Chrome-136      Macos-15     curl_cffi
Safari-17.2     Ios-17.2     curl_cffi
...
Chrome-152      Macos-26     curl_cffi
Chrome-152      Windows-10   curl_cffi
```

`curl_cffi` が入っていなければ、`Source` の列が `curl_cffi (unavailable)` になり、どれも使えない。

```console
$ yt-dlp --impersonate chrome URL
$ yt-dlp --impersonate chrome:windows-10 URL
```

値は `クライアント:OS` の形で、`chrome` のようにバージョンを省くと、使えるなかから選ばれる。

extractor が必要だと判断したサイトでは、指定しなくても自動でまねる。自分で `--impersonate` を付けるのは、汎用の extractor が扱うサイトで 403 になるときなど、限られた場面である。すべての通信に付けると、ダウンロードが遅く不安定になることがあるので、設定ファイルには書かないほうがよい。

## ヘッダーを足す

`--add-headers` は、HTTP ヘッダーを足す。`名前:値` の形で渡す。

```console
$ yt-dlp --add-headers 'Referer:https://example.com/' URL
```

特定のページからのリンクでないと動画を配らないサイトで、`Referer` を渡すのに使う。

## 証明書の検証

社内のプロキシが通信を検査している環境では、HTTPS の証明書の検証に失敗することがある。yt-dlp は、`certifi` が入っていれば、OS の証明書ではなく `certifi` の証明書を使う。OS に登録した社内の証明書を使わせるには、`--compat-options no-certifi` を付ける。

`--no-check-certificates` は、証明書の検証をやめる。通信の相手が本物かを確かめなくなるので、原因の切り分けのほかには使わない。
