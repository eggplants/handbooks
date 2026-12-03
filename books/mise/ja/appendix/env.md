# 環境変数の一覧

mise のふるまいを変える環境変数をまとめる。これらは mise を起動する環境（シェルの設定ファイルや CI のジョブ）で設定する。`mise.toml` の `[env]` に書いても効かない。mise が `[env]` を読むのは、これらを読み終えたあとだからである。

## 設定に対応する変数

`[settings]` に書ける設定には、それぞれ対応する環境変数がある。名前は `MISE_` に、設定の名前を大文字にして、`.` を `_` に変えたものを続ける。環境変数は設定ファイルの値より強い。

| 環境変数 | 設定 | 内容 |
|---|---|---|
| `MISE_JOBS` | `jobs` | 並列に実行する数 |
| `MISE_YES` | `yes` | 確認に、すべて「はい」と答える |
| `MISE_QUIET` | `quiet` | エラー以外の出力を止める |
| `MISE_LOCKED` | `locked` | インストールに、ロックファイルの URL を必須にする |
| `MISE_OFFLINE` | `offline` | HTTP のリクエストをすべて止める |
| `MISE_MINIMUM_RELEASE_AGE` | `minimum_release_age` | 公開されて間もないバージョンを選ばない期間 |
| `MISE_TASK_OUTPUT` | `task.output` | `mise run` の出力の形式 |
| `MISE_TRUSTED_CONFIG_PATHS` | `trusted_config_paths` | 尋ねずに信頼するディレクトリ |
| `MISE_NO_ENV` | `no_env` | 設定ファイルの `[env]` を読まない。`--no-env` と同じ |
| `MISE_NO_HOOKS` | `no_hooks` | フックを実行しない。`--no-hooks` と同じ |

## 設定ファイルの読み込みを変える変数

| 環境変数 | 内容 |
|---|---|
| `MISE_ENV` | 読み込む環境。`mise.<環境>.toml` が読まれる。カンマで区切って複数書ける。`-E` と同じ |
| `MISE_<ツール>_VERSION` | そのツールのバージョン。すべての設定ファイルの指定より強い。`mise shell` が設定する |
| `MISE_NO_CONFIG` | `1` にすると、設定ファイルを一つも読まない。`--no-config` と同じ |
| `MISE_GLOBAL_CONFIG_FILE` | グローバル設定として読むファイル |
| `MISE_IGNORED_CONFIG_PATHS` | 設定ファイルを読まないディレクトリ |
| `MISE_SAFE` | `1` にすると、セーフモードになる。プロジェクトの `[env]` と `[settings]` が無視される |

`MISE_<ツール>_VERSION` の名前はツールの名前を大文字にして、`-` を `_` に変える。`node` なら `MISE_NODE_VERSION` になる。

## ディレクトリを変える変数

| 環境変数 | 既定の場所 | 中身 |
|---|---|---|
| `MISE_CONFIG_DIR` | `~/.config/mise` | グローバル設定 |
| `MISE_DATA_DIR` | `~/.local/share/mise` | インストールしたツール、プラグイン、shim |
| `MISE_CACHE_DIR` | `~/.cache/mise` | キャッシュ |
| `MISE_STATE_DIR` | `~/.local/state/mise` | 信頼の記録、dotfiles の履歴などの状態 |
| `MISE_INSTALLS_DIR` | `~/.local/share/mise/installs` | ツールの実体 |

シェル、エディター、CI で、同じ値にそろえる。場所によって値が違うと、あるコマンドがインストールしたツールを、別のコマンドが見つけられなくなる。

## ログと出力の変数

| 環境変数 | 内容 |
|---|---|
| `MISE_DEBUG` | `1` にすると、デバッグのログを出す。`-v` と同じ |
| `MISE_TRACE` | `1` にすると、さらに詳しいログを出す。`-vv` と同じ |
| `MISE_LOG_LEVEL` | ログのレベル。`trace`、`debug`、`info`、`warn`、`error` |
| `MISE_LOG_FILE` | ログを、このファイルにも書く |
| `MISE_LOG_HTTP` | `1` にすると、mise が送った HTTP のリクエストをすべて表示する |
| `MISE_TIMINGS` | `1` にすると、コマンドの各段階にかかった時間を表示する |
| `NO_COLOR` | 設定すると、出力に色を付けない |

うまく動かないときは、`MISE_DEBUG=1` を付けて実行すると、どの設定ファイルを読み、どのバックエンドに何を問い合わせたかが分かる。

## 認証の変数

| 環境変数 | 内容 |
|---|---|
| `MISE_GITHUB_TOKEN`、`GITHUB_TOKEN` | GitHub の API に使うトークン。回数の制限を緩め、プライベートリポジトリからのインストールを可能にする |
| `MISE_GITLAB_TOKEN`、`GITLAB_TOKEN` | GitLab の API に使うトークン |
| `MISE_SOPS_AGE_KEY`、`MISE_SOPS_AGE_KEY_FILE` | SOPS で暗号化したファイルを復号する鍵 |

`MISE_GITHUB_TOKEN` と `GITHUB_TOKEN` の両方があれば、`MISE_GITHUB_TOKEN` が使われる。どのトークンが使われるかは、`mise token github` で確かめられる。

## インストールスクリプトが読む変数

`curl https://mise.run | sh` のインストールスクリプトが読む変数である。mise 自身は読まない。

| 環境変数 | 内容 |
|---|---|
| `MISE_VERSION` | インストールするバージョン（`v2026.11.14` など） |
| `MISE_INSTALL_PATH` | 実行ファイルを置くパス。既定は `~/.local/bin/mise` |
| `MISE_INSTALL_MUSL` | `1` にすると、musl 版を入れる |

## `mise` がタスクに渡す変数

タスクを実行するとき、mise は次の変数を設定する。

| 環境変数 | 内容 |
|---|---|
| `MISE_TASK_NAME` | 実行しているタスクの名前 |
| `MISE_CONFIG_ROOT` | タスクを定義している設定のルート |
| `MISE_ORIGINAL_CWD` | `mise run` を実行したディレクトリ |
| `usage_<名前>` | `usage` で定義した引数とフラグの値 |
