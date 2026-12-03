# `mise settings`: `mise` 自体のふるまいを変える

ここまでの設定はプロジェクトのためのものだった。使うツール、渡す環境変数、実行するタスク。これとは別に、mise 自身の動き方を変える項目がある。並列に実行する数、足りないツールを自動で入れるかどうか、公開直後のバージョンを避ける期間。これらは `[settings]` に書く。

## 設定を読み書きする

`mise settings set` は、グローバル設定の `[settings]` に書き込む。

```console
$ mise settings set jobs 2
$ mise settings get jobs
2
$ cat ~/.config/mise/config.toml
[tools]
node = "lts"

[settings]
jobs = 2
```

`mise settings jobs=2` と書いても同じである。プロジェクトの設定ファイルに書くときは、`--local` を付ける。

`mise settings ls` は、設定ファイルに書かれている値を、ファイルと一緒に表示する。

```console
$ mise settings ls
jobs  2 ~/.config/mise/config.toml
```

既定値も含めたすべての設定は `--all` で見られる。対象バージョンには、200 を超える設定がある。

```console
$ mise settings ls --all | grep -E "^(jobs|minimum_release_age|auto_install|experimental) "
auto_install                                true
experimental                                false
jobs                                        8
minimum_release_age                         "7d"
```

値を消して既定に戻すには、`mise settings unset jobs` を使う。配列の設定に値を足すには、`mise settings add` を使う。

## どの値が使われるか

同じ設定が複数の場所にあるときは、次の順で、最初に見つかったものが使われる。

1. コマンドラインのオプション（`--jobs`、`--yes` など）
2. 設定に対応する環境変数（`MISE_JOBS` など）
3. グローバル設定の上書き用のファイル（`config.override.toml`）の `[settings]`
4. プロジェクトの設定ファイルの `[settings]`。カレントディレクトリに近いものから
5. グローバル設定の `[settings]`
6. システムの設定（`/etc/mise/config.toml`）の `[settings]`
7. 既定値

環境変数の名前は `MISE_` に、設定の名前を大文字にして、`.` を `_` に変えたものを続ける。`task.output` なら `MISE_TASK_OUTPUT` になる。

```console
$ MISE_JOBS=8 mise settings get jobs
8
```

CI では設定ファイルを置かずに、環境変数で設定するのが手軽である。

## グローバル設定でしか効かない設定

一部の設定はプロジェクトの設定ファイルに書いても無視される。mise が何を実行し、信頼し、確認なしに進めるかを決める設定である。クローンしたリポジトリが、これらを勝手に変えられないようにするためで、`yes`（確認にすべて「はい」と答える）、`trusted_config_paths`、`paranoid` などがある。プロジェクトに書くと、無視したという警告が出る。

## よく使う設定

| 設定 | 既定値 | 内容 |
|---|---|---|
| `jobs` | `8` | 並列に実行する数。ツールのインストールやタスクの実行に使われる |
| `auto_install` | `true` | 足りないツールを、コマンドが必要としたときに自動でインストールする |
| `not_found_auto_install` | `true` | シェルがコマンドを見つけられなかったときに、そのコマンドを提供するツールをインストールする |
| `minimum_release_age` | 24 時間 | 公開されて間もないバージョンを選ばない期間 |
| `lockfile` | 未設定 | `true` にすると、ロックファイルを自動で作る |
| `locked` | 未設定 | `true` にすると、インストールにロックファイルの URL を必須にする。`--locked` と同じ |
| `pin` | 未設定 | `true` にすると、`mise use` が完全なバージョンを書く。`--pin` と同じ |
| `idiomatic_version_file_enable_tools` | 空 | `.nvmrc` などのバージョンファイルを読むツール |
| `trusted_config_paths` | 空 | 設定ファイルを、尋ねずに信頼するディレクトリ |
| `experimental` | `false` | 実験的な機能を有効にする |
| `offline` | 未設定 | HTTP のリクエストをすべて止め、インストール済みのツールとキャッシュだけを使う |

設定の一覧と、それぞれの環境変数は、公式ドキュメントの Settings（<https://mise.jdx.dev/configuration/settings.html>）にある。

## 実験的な機能

対象バージョンの `mise --help` には、`[experimental]` と付いたサブコマンドがある（`mise daemons`、`mise deps`、`mise oci`、`mise secrets` など）。これらは `experimental` の設定を有効にしないと使えず、リリースごとに仕様が変わりうる。本書では扱わない。
