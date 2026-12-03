# Summary

- [はじめに](README.md)

## 第 1 部 イントロダクション

- [イントロダクション](intro/README.md)
  - [`mise` とはなにか](intro/what.md)
  - [動作環境](intro/requirements.md)
  - [`mise` の導入](intro/install.md)
- [基本的な使い方](basics/README.md)
  - [`mise use`: ツールを入れて設定に書く](basics/use.md)
  - [`mise set`: 環境変数を設定に書く](basics/set.md)
  - [`mise run`: タスクを実行する](basics/run.md)
  - [`mise activate`: シェルに組み込む](basics/activate.md)

## 第 2 部 使い方

- [ツールのバージョンが決まるまで](tools/README.md)
  - [バージョンの指定](tools/versions.md)
  - [`mise install` / `mise ls` / `mise prune`: 入れる・確かめる・片付ける](tools/install.md)
  - [`mise exec` / `mise shell`: 一時的に使う](tools/exec.md)
  - [バックエンド: `npm:` や `github:` から入れる](tools/backends.md)
  - [`mise.lock`: 解決したバージョンを固定する](tools/lock.md)
  - [`mise outdated` / `mise upgrade`: 新しくする](tools/upgrade.md)
  - [`.tool-versions` や `.nvmrc` を読む](tools/version-files.md)
- [シェルとの統合](shell/README.md)
  - [shim: エディターやスクリプトから使う](shell/shims.md)
- [環境変数](env/README.md)
  - [`_.file` / `_.path` / `_.source`: ファイルやスクリプトから読む](env/directives.md)
  - [値の書き方: テンプレート、必須の変数、秘密の値](env/values.md)
- [タスク](tasks/README.md)
  - [`[tasks]`: `mise.toml` にタスクを書く](tasks/toml.md)
  - [ファイルタスク: スクリプトをタスクにする](tasks/file.md)
  - [`usage`: 引数とフラグを受け取る](tasks/arguments.md)
  - [`sources` / `outputs`: 変わったときだけ実行する](tasks/sources.md)
- [設定ファイルの重なり方](config/README.md)
  - [`mise.local.toml` と `MISE_ENV`: 人と環境で設定を分ける](config/environments.md)
  - [`mise trust`: 設定ファイルを信頼する](config/trust.md)
  - [`mise settings`: `mise` 自体のふるまいを変える](config/settings.md)
- [dotfiles](dotfiles/README.md)
  - [`mise dot track`: その場で履歴を取る](dotfiles/track.md)
  - [`mise dot apply`: リポジトリから配る](dotfiles/deploy.md)
  - [`line` / `block`: ファイルの一部だけを書き換える](dotfiles/edits.md)
  - [`mise dot origin` / `mise dot sync`: マシン間で共有する](dotfiles/sync.md)
- [bootstrap](bootstrap/README.md)
  - [`mise bootstrap`: 宣言して適用する](bootstrap/apply.md)
  - [`[bootstrap.packages]`: OS のパッケージを入れる](bootstrap/packages.md)
  - [リポジトリ、フック、`bootstrap` タスク](bootstrap/repos.md)
  - [`--from` / `--adopt`: リポジトリからマシンを作る](bootstrap/from.md)

## 第 3 部 レシピ

- [新しいマシンを一から用意する](recipes/new-machine.md)
- [GitHub Actions で使う](recipes/github-actions.md)
- [Docker イメージで使う](recipes/docker.md)
- [`asdf` や `nvm` から移る](recipes/migrate.md)

## 付録

- [設定ファイルと置き場所の一覧](appendix/files.md)
- [環境変数の一覧](appendix/env.md)
- [コマンドの一覧](appendix/commands.md)
