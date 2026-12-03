# 設定ファイルと置き場所の一覧

mise が読み書きするファイルとディレクトリを、一か所にまとめる。それぞれの説明はリンク先のページにある。

## プロジェクトの設定ファイル

一つのディレクトリの中で、上にあるものほど強い。

| ファイル | 用途 |
|---|---|
| `mise.<環境>.local.toml` | ある環境での、自分だけの上書き |
| `mise.local.toml` | 自分だけの上書き。Git の管理から外す |
| `mise.<環境>.toml` | `MISE_ENV` や `-E` で環境を選んだときに読まれる設定 |
| `mise.toml` | チームで共有する設定 |
| `mise/config.toml`、`.mise/config.toml`、`.config/mise.toml`、`.config/mise/config.toml` | 設定をサブディレクトリに置くとき |
| `mise/conf.d/*.toml`、`.mise/conf.d/*.toml`、`.config/mise/conf.d/*.toml` | 分割した設定。名前の順に読まれる |
| `.tool-versions` | asdf と共有するツールのバージョン |
| `.nvmrc`、`.python-version` など | ほかのツールのバージョンファイル。ツールごとに有効にしたときだけ読まれる |

重なり方は[「設定ファイルの重なり方」](../config/README.md)と[「`mise.local.toml` と `MISE_ENV`: 人と環境で設定を分ける」](../config/environments.md)を、バージョンファイルは[「`.tool-versions` や `.nvmrc` を読む」](../tools/version-files.md)を参照してほしい。

## プロジェクトに置かれる、そのほかのファイル

| ファイル | 用途 |
|---|---|
| `mise.lock` | `mise.toml` のツールの、解決済みのバージョン、URL、チェックサム。コミットする |
| `mise.<環境>.lock`、`mise.local.lock` | `mise.<環境>.toml`、`mise.local.toml` のツールのロックファイル |
| `.mise/locks/` | `npm:` や `pypi:` のツールの、依存の記録。コミットする |
| `mise-tasks/` | ファイルタスク。`.mise-tasks/`、`mise/tasks/`、`.mise/tasks/`、`.config/mise/tasks/` も読まれる |
| `.miserc.toml` | ほかの設定より先に読まれる設定。既定の環境の選択などを書く |

ロックファイルは[「`mise.lock`: 解決したバージョンを固定する」](../tools/lock.md)、ファイルタスクは[「ファイルタスク: スクリプトをタスクにする」](../tasks/file.md)で説明している。

## グローバル設定

`~/.config/mise` に置く。プロジェクトの設定より弱い。

| ファイル | 用途 |
|---|---|
| `config.toml` | グローバル設定。`mise use -g` と `mise settings set` が書き込む |
| `config.local.toml` | そのマシンだけの設定。dotfiles の履歴で共有されない。`mise dot origin set` が、オリジンの場所を書き込む |
| `config.<環境>.toml` | 環境を選んだときに読まれるグローバル設定 |
| `config.override.toml` | プロジェクトの設定より強い上書き |
| `conf.d/*.toml` | 分割したグローバル設定 |
| `tasks/` | どのディレクトリからでも実行できるファイルタスク |
| `mise.lock` | グローバル設定のツールのロックファイル。`mise lock --global` が作る |
| `miserc.toml`、`miserc.local.toml` | ほかの設定より先に読まれる設定 |

システム全体の設定は `/etc/mise/config.toml` で、グローバル設定より弱い。

## データの置き場所

Linux と macOS での既定の場所である。

| ディレクトリ | 中身 | 変える環境変数 |
|---|---|---|
| `~/.config/mise` | グローバル設定 | `MISE_CONFIG_DIR` |
| `~/.local/share/mise` | インストールしたツール、プラグイン、shim | `MISE_DATA_DIR` |
| `~/.local/share/mise/installs/<ツール>/<バージョン>` | ツールの実体 | `MISE_INSTALLS_DIR` |
| `~/.local/share/mise/shims` | shim | `shims_dir` の設定 |
| `~/.local/share/mise/bootstrap-repo` | `mise bootstrap --from` が取得したリポジトリ | |
| `~/.local/state/mise` | 信頼の記録、読み込んだ設定ファイルの記録、タスクの実行の記録、dotfiles の履歴 | `MISE_STATE_DIR` |
| `~/.local/state/mise/history/repo.git` | dotfiles の履歴の Git リポジトリ | |
| `~/.cache/mise`（macOS では `~/Library/Caches/mise`） | 作り直せるデータ。ツールのバージョンの一覧など | `MISE_CACHE_DIR` |

`XDG_CONFIG_HOME`、`XDG_DATA_HOME`、`XDG_STATE_HOME`、`XDG_CACHE_HOME` を設定していれば、それぞれの下の `mise` が使われる。Windows では、グローバル設定は `%USERPROFILE%\.config\mise`、ツールは `%LOCALAPPDATA%\mise` に置かれる。

`mise doctor` は、実際に使われているディレクトリを表示する。

```console
$ mise doctor | sed -n "/^dirs:/,/^$/p"
dirs:
  cache: ~/.cache/mise
  config: ~/.config/mise
  data: ~/.local/share/mise
  shims: ~/.local/share/mise/shims
  system_shims: /usr/local/share/mise/shims
  state: ~/.local/state/mise

```

キャッシュは `mise cache clear` で消せる。消しても、インストールしたツールは残る。状態のディレクトリ（`~/.local/state/mise`）を消すと、信頼の記録と dotfiles の履歴が失われる。

## `mise.toml` のセクション

本書で扱ったセクションをまとめる。

| セクション | 内容 | 説明しているページ |
|---|---|---|
| `[tools]` | ツールとバージョンの指定 | [「ツールのバージョンが決まるまで」](../tools/README.md) |
| `[env]` | 環境変数 | [「環境変数」](../env/README.md) |
| `[tasks]` | タスク | [「タスク」](../tasks/README.md) |
| `[task_config]` | タスクの読み込み方 | [「ファイルタスク: スクリプトをタスクにする」](../tasks/file.md) |
| `[settings]` | mise 自身の設定 | [「`mise settings`: `mise` 自体のふるまいを変える」](../config/settings.md) |
| `min_version` | 必要な mise のバージョン | [「設定ファイルの重なり方」](../config/README.md) |
| `[dotfiles]` | 追跡、配置、部分的な編集 | [「dotfiles」](../dotfiles/README.md) |
| `[bootstrap]` | マシンのセットアップ | [「bootstrap」](../bootstrap/README.md) |

このほかに、テンプレートだけで使う値を置く `[vars]`、ディレクトリの出入りなどでコマンドを実行する `[hooks]`、ツールの名前に別名を付ける `[tool_alias]` などがある。全体は公式ドキュメントの <https://mise.jdx.dev/configuration.html> にある。
