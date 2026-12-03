# コマンドの一覧

本書で扱ったコマンドを、目的ごとにまとめる。括弧の中は別名である。それぞれのオプションは `mise <コマンド> --help` で見られる。

## ツール

| コマンド | 内容 | 説明しているページ |
|---|---|---|
| `mise use <ツール>@<バージョン>`（`u`） | ツールをインストールし、設定に書く | [「`mise use`: ツールを入れて設定に書く」](../basics/use.md) |
| `mise unuse <ツール>`（`rm`、`remove`） | 設定から外し、使われなくなったインストールを消す | [「`mise install` / `mise ls` / `mise prune`: 入れる・確かめる・片付ける」](../tools/install.md) |
| `mise install`（`i`） | 設定に書かれたツールをインストールする | 同上 |
| `mise uninstall <ツール>@<バージョン>` | インストールを消す | 同上 |
| `mise prune` | どの設定からも使われていないバージョンを消す | 同上 |
| `mise ls`（`list`） | インストール済みのバージョンと、有効なバージョンを一覧する | 同上 |
| `mise where <ツール>` | インストール先を表示する | 同上 |
| `mise which <コマンド>` | コマンドの実体のパスを表示する | 同上 |
| `mise tool <ツール>` | ツールのバックエンドやバージョンを表示する | 同上 |
| `mise ls-remote <ツール>` | インストールできるバージョンを一覧する | [「バージョンの指定」](../tools/versions.md) |
| `mise latest <ツール>@<指定>` | 指定に合う最新のバージョンを表示する | 同上 |
| `mise exec -- <コマンド>`（`x`） | ツールと環境変数を用意して、コマンドを実行する | [「`mise exec` / `mise shell`: 一時的に使う」](../tools/exec.md) |
| `mise shell <ツール>@<バージョン>`（`sh`） | いまのシェルでだけ、バージョンを切り替える | 同上 |
| `mise en` | ツールと環境変数を用意した、新しいシェルを開く | 同上 |
| `mise registry` | レジストリの名前とバックエンドを一覧する | [「バックエンド: `npm:` や `github:` から入れる」](../tools/backends.md) |
| `mise search <語>` | ツールを名前と説明で探す | 同上 |
| `mise backends ls` | バックエンドを一覧する | 同上 |
| `mise lock` | ロックファイルを作る、更新する | [「`mise.lock`: 解決したバージョンを固定する」](../tools/lock.md) |
| `mise outdated` | 新しいバージョンがあるツールを一覧する | [「`mise outdated` / `mise upgrade`: 新しくする」](../tools/upgrade.md) |
| `mise upgrade`（`up`） | ツールを新しくする | 同上 |
| `mise self-update` | mise 自身を新しくする | 同上 |

## シェル

| コマンド | 内容 | 説明しているページ |
|---|---|---|
| `mise activate <シェル>` | シェルに組み込むためのスクリプトを出力する | [「`mise activate`: シェルに組み込む」](../basics/activate.md) |
| `mise deactivate` | いまのシェルで、組み込みを解除する | [「シェルとの統合」](../shell/README.md) |
| `mise reshim` | shim を作り直す | [「shim: エディターやスクリプトから使う」](../shell/shims.md) |
| `mise completion <シェル>` | 補完のスクリプトを出力する | [「`mise` の導入」](../intro/install.md) |
| `mise doctor`（`dr`） | 設定を点検し、問題を報告する | 同上 |
| `mise implode` | mise と、そのデータを消す | 同上 |

## 環境変数

| コマンド | 内容 | 説明しているページ |
|---|---|---|
| `mise set <名前>=<値>` | 環境変数を設定に書く。引数なしで一覧する | [「`mise set`: 環境変数を設定に書く」](../basics/set.md) |
| `mise unset <名前>` | 環境変数を設定から消す | 同上 |
| `mise env`（`e`） | mise が用意する環境を出力する | [「環境変数」](../env/README.md) |

## タスク

| コマンド | 内容 | 説明しているページ |
|---|---|---|
| `mise run <タスク>`（`r`） | タスクと、その依存を実行する | [「`mise run`: タスクを実行する」](../basics/run.md) |
| `mise tasks ls` | タスクを一覧する | 同上 |
| `mise tasks info <タスク>` | タスクの定義を表示する | [「`[tasks]`: `mise.toml` にタスクを書く」](../tasks/toml.md) |
| `mise tasks deps <タスク>` | タスクの依存を木の形で表示する | 同上 |
| `mise tasks add <タスク> -- <コマンド>` | タスクを設定に書き足す | 同上 |
| `mise watch <タスク>`（`w`） | ファイルが変わるたびに、タスクを実行し直す | [「`sources` / `outputs`: 変わったときだけ実行する」](../tasks/sources.md) |

## 設定

| コマンド | 内容 | 説明しているページ |
|---|---|---|
| `mise config ls` | 読み込まれている設定ファイルを一覧する | [「設定ファイルの重なり方」](../config/README.md) |
| `mise config get <キー>` | 設定ファイルの値を表示する | |
| `mise trust` | 設定ファイルを信頼する | [「`mise trust`: 設定ファイルを信頼する」](../config/trust.md) |
| `mise untrust` | 信頼を取り消す | 同上 |
| `mise settings ls` | 設定を一覧する | [「`mise settings`: `mise` 自体のふるまいを変える」](../config/settings.md) |
| `mise settings set <名前> <値>` | 設定を書く | 同上 |
| `mise settings add <名前> <値>` | 配列の設定に、値を足す | 同上 |
| `mise settings unset <名前>` | 設定を消す | 同上 |
| `mise cache clear` | キャッシュを消す | [「設定ファイルと置き場所の一覧」](files.md) |
| `mise generate github-action` | GitHub Actions のワークフローを出力する | [「GitHub Actions で使う」](../recipes/github-actions.md) |
| `mise generate config` | `.tool-versions` などから `mise.toml` を作る | [「`asdf` や `nvm` から移る」](../recipes/migrate.md) |

## dotfiles

`mise dotfiles` は、`mise dot` と短く書ける。

| コマンド | 内容 | 説明しているページ |
|---|---|---|
| `mise dot track <パス>` | ファイルやディレクトリを追跡する | [「`mise dot track`: その場で履歴を取る」](../dotfiles/track.md) |
| `mise dot untrack <パス>` | 追跡をやめる | 同上 |
| `mise dot save` | 追跡中のファイルの、いまの内容を保存する | 同上 |
| `mise dot status`（`ls`） | dotfiles と履歴の状態を表示する | 同上 |
| `mise dot history` | チェックポイントを一覧する | 同上 |
| `mise dot history diff` | チェックポイントの差分を表示する | 同上 |
| `mise dot rollback <パス>` | 前のバージョンに戻す | 同上 |
| `mise dot undo` | 直前の操作が追跡中のファイルに行った変更を、取り消す | 同上 |
| `mise dot watch` | 追跡中のファイルを見張り、変わるたびに保存する | 同上 |
| `mise dot apply` | `[dotfiles]` の宣言を適用する | [「`mise dot apply`: リポジトリから配る」](../dotfiles/deploy.md) |
| `mise dot diff` | 適用したら何が変わるかを表示する | 同上 |
| `mise dot add <パス>` | 配置先の内容を、原本に取り込む | 同上 |
| `mise dot unapply` | 配置したファイルと編集を取り除く | [「`line` / `block`: ファイルの一部だけを書き換える」](../dotfiles/edits.md) |
| `mise dot origin set <URL>` | 履歴の共有先を設定する | [「`mise dot origin` / `mise dot sync`: マシン間で共有する」](../dotfiles/sync.md) |
| `mise dot sync` | チェックポイントを送り、ほかのマシンの変更を取得する | 同上 |
| `mise dot pull` | 取得した変更を、ファイルに書く | 同上 |
| `mise dot conflicts <パス>` | 衝突している二つのバージョンを比べる | 同上 |

## bootstrap

`mise bootstrap` は、`mise bs` と短く書ける。

| コマンド | 内容 | 説明しているページ |
|---|---|---|
| `mise bootstrap` | 宣言をすべて適用する | [「`mise bootstrap`: 宣言して適用する」](../bootstrap/apply.md) |
| `mise bootstrap --dry-run` | 何が行われるかを表示する | 同上 |
| `mise bootstrap status` | 宣言ごとの状態を表示する | 同上 |
| `mise bootstrap plan` | 状態を比べられる宣言について、変更の一覧を表示する | [「`[bootstrap.packages]`: OS のパッケージを入れる」](../bootstrap/packages.md) |
| `mise bootstrap packages status` | パッケージの状態を表示する | 同上 |
| `mise bootstrap packages apply` | パッケージをインストールする | 同上 |
| `mise bootstrap packages use <パッケージ>` | パッケージを設定に書き足し、インストールする | 同上 |
| `mise bootstrap packages upgrade` | インストール済みのパッケージを新しくする | 同上 |
| `mise bootstrap repos status` | リポジトリの状態を表示する | [「リポジトリ、フック、`bootstrap` タスク」](../bootstrap/repos.md) |
| `mise bootstrap services apply` | サービスを導入する | [「`mise dot track`: その場で履歴を取る」](../dotfiles/track.md) |
| `mise bootstrap --from <URL>` | リポジトリを取得し、その設定を適用する | [「`--from` / `--adopt`: リポジトリからマシンを作る」](../bootstrap/from.md) |
| `mise bootstrap --adopt <URL>` | リポジトリを、このマシンの設定として取り込む | 同上 |

## 本書で扱っていないコマンド

対象バージョンには、このほかに次のコマンドがある。

| コマンド | 内容 |
|---|---|
| `mise plugins` | asdf や vfox のプラグインを管理する |
| `mise tool-alias`、`mise shell-alias` | ツールの名前の別名と、シェルのエイリアスを管理する |
| `mise sync` | nvm や pyenv など、ほかのツールがインストールしたバージョンを、mise から使えるようにする |
| `mise link` | 自分でビルドしたツールを、mise のバージョンとして登録する |
| `mise edit`、`mise fmt` | `mise.toml` を対話的に編集する、整形する |
| `mise vars` | テンプレート用の値（`[vars]`）を管理する |
| `mise token` | Git のホストに使われるトークンを表示する |
| `mise ssh`、`mise bootstrap remote` | SSH で、ほかのマシンをセットアップする |
| `mise mcp`、`mise lsp` | MCP サーバーと、LSP サーバーを起動する |
| `mise daemons`、`mise deps`、`mise oci`、`mise secrets` | 実験的な機能 |
