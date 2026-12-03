# 設定ファイルと環境変数の一覧

yt-dlp が読むファイルと環境変数を、場所ごとにまとめる。設定ファイルの書き方と優先順位は[「設定ファイル」](../config/README.md)で説明した。

## 設定ファイル

上にあるものほど優先される。コマンドラインのオプションはどの設定ファイルよりも優先される。

| 種類 | 場所 |
|---|---|
| 指定したファイル | `--config-locations` で渡したファイル。ディレクトリを渡すと、その中の `yt-dlp.conf` |
| ポータブル | 実行ファイルと同じディレクトリの `yt-dlp.conf`。ソースから実行するときは、`yt_dlp` の親ディレクトリ |
| ホーム | `-P` で指定した保存先の `yt-dlp.conf`。`-P` がなければカレントディレクトリ |
| ユーザー | 下の表の候補のうち、最初に見つかった一つ |
| システム | `/etc/yt-dlp.conf`、`/etc/yt-dlp/config`、`/etc/yt-dlp/config.txt` のうち、最初に見つかった一つ |

ユーザーの設定ファイルの候補は次の順に探される。

| 順 | 場所 |
|---|---|
| 1 | `${XDG_CONFIG_HOME}/yt-dlp.conf` |
| 2 | `${XDG_CONFIG_HOME}/yt-dlp/config` |
| 3 | `${XDG_CONFIG_HOME}/yt-dlp/config.txt` |
| 4 | `${APPDATA}/yt-dlp.conf` |
| 5 | `${APPDATA}/yt-dlp/config` |
| 6 | `${APPDATA}/yt-dlp/config.txt` |
| 7 | `~/yt-dlp.conf` |
| 8 | `~/yt-dlp.conf.txt` |
| 9 | `~/.yt-dlp/config` |
| 10 | `~/.yt-dlp/config.txt` |

Linux と macOS では 2 が、Windows では 5 が勧められている。4 から 6 は、`APPDATA` が設定されているときだけ探される。

## そのほかのファイルとディレクトリ

| 場所 | 内容 | 変えるオプション |
|---|---|---|
| `${XDG_CACHE_HOME}/yt-dlp` | キャッシュ | `--cache-dir`、`--no-cache-dir` |
| `~/.netrc` | ID とパスワード。`--netrc` を付けたときだけ読まれる | `--netrc-location` |
| `${XDG_CONFIG_HOME}/yt-dlp/plugins/` | プラグイン | `--plugin-dirs`、`--no-plugin-dirs` |
| `${XDG_CONFIG_HOME}/yt-dlp-plugins/` | プラグイン | 同上 |
| `~/.yt-dlp/plugins/`、`~/yt-dlp-plugins/` | プラグイン | 同上 |
| `/etc/yt-dlp/plugins/`、`/etc/yt-dlp-plugins/` | システムのプラグイン | 同上 |

Windows では、プラグインは `${APPDATA}/yt-dlp/plugins/` と `${APPDATA}/yt-dlp-plugins/` からも読まれる。実行ファイルと同じディレクトリの `yt-dlp-plugins/` も対象になる。

## 環境変数

| 環境変数 | 設定しないとき | 内容 |
|---|---|---|
| `XDG_CONFIG_HOME` | `~/.config` | 設定ファイルとプラグインを探すディレクトリ |
| `XDG_CACHE_HOME` | `~/.cache` | キャッシュを置くディレクトリ |
| `APPDATA` | | Windows で、設定ファイルとプラグインを探すディレクトリ |
| `HOME` | | `~` の指す場所。Windows では、なければ `USERPROFILE` が使われる |
| `PATH` | | ffmpeg、JavaScript ランタイム、外部のダウンローダーを探す場所 |
| `HTTP_PROXY`、`HTTPS_PROXY`、`ALL_PROXY` | | プロキシ。`--proxy` を付けると使われない |
| `NO_PROXY` | | プロキシを通さないホスト |
| `NO_COLOR` | | 値があると、出力に色を付けない |
| `YTDLP_NO_PLUGINS` | | 値があると、プラグインを読み込まない |
| `YTDLP_NO_LAZY_EXTRACTORS` | | 値があると、extractor の遅延読み込みを使わない。開発者向け |
| `SSLKEYLOGFILE` | | TLS の鍵を書き出すファイル。通信の解析に使う |

パスを受け取るオプション（`-o`、`-P`、`--config-locations` など）の値の中では、`~` と `${変数}` が展開される。Windows でも、`%変数%` に加えて `${変数}` の書き方が使える。

## 設定ファイルに書くとよいもの、書かないほうがよいもの

設定ファイルに書くと、すべての実行に適用される。

書いておくと便利なもの。

- 保存先とファイル名（`-P`、`-o`）
- 画質の上限（`-S res:1080`）
- 字幕の言語（`--sub-langs`）
- JavaScript ランタイム（`--js-runtimes`）
- うっかり再生リスト全体を取らないための `--no-playlist`
- 自分用のエイリアス（`--alias`）

書かないほうがよいもの。

- `--cookies-from-browser`。すべての実行がログインした状態になり、アカウントが制限される危険が増える
- `--extractor-args` でのクライアントの指定。yt-dlp の更新で既定が良くなっても、古い指定が残る
- `--impersonate`。すべての通信が遅くなることがある
- `-x` や `-f` のような、用途によって変えたいもの。エイリアスにするか、別の設定ファイルにして `--config-locations` で読ませる
