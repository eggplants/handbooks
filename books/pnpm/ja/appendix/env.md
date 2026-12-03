# 環境変数の一覧

## `pnpm` が読む環境変数

| 変数 | 内容 |
|---|---|
| `PNPM_CONFIG_<名前>`、`pnpm_config_<名前>` | 設定の値。`PNPM_CONFIG_MINIMUM_RELEASE_AGE=60` のように、設定の名前を大文字の snake_case にして付ける。`pnpm-workspace.yaml` より優先される（[「設定の置き場所」](../config/README.md)） |
| `PNPM_HOME` | pnpm のホームディレクトリ。グローバルパッケージ、そのコマンドを置く `bin`、既定のストアがここに入る |
| `PNPM_CONFIG_HOME` | グローバルの `config.yaml` と `auth.ini` を置くディレクトリ |
| `XDG_CONFIG_HOME`、`XDG_DATA_HOME`、`XDG_CACHE_HOME`、`XDG_STATE_HOME` | 設定、データ、キャッシュ、状態を置く場所の基点 |
| `CI` | CI の上だと判定させる。ロックファイルがあれば `--frozen-lockfile` が既定になる。`CI=false` で判定を止める（[「`pnpm install`: ロックファイルどおりに入れる」](../basics/install.md)） |
| `NO_COLOR` | 空でない値を入れると、出力に色を付けない |
| `PNPM_SHIM_BYPASS` | `1` にすると、グローバルの `node` などがプロジェクトの固定を無視する（[「`devEngines.runtime`: Node.js のバージョンを固定する」](../versions/runtime.md)） |
| `npm_config_userconfig` | 認証の設定を読むユーザーの `.npmrc` の場所。`npm_config_*` のうち、pnpm が読む数少ない変数の一つ |

**`npm_config_registry` のような `npm_config_*` の変数はほとんど読まない。** 読むのは、上の `npm_config_userconfig`、ワークスペースの場所を決める `NPM_CONFIG_WORKSPACE_DIR`、`npm_config_//registry.example.com/:_authToken` のような URL ごとの認証だけである。ほかは `pnpm_config_*` に書き換える。

## 導入のスクリプトが読む環境変数

| 変数 | 内容 |
|---|---|
| `PNPM_VERSION` | 入れる pnpm のバージョン |
| `PNPM_NO_MODIFY_PATH` | `1` にすると、シェルの設定ファイルを書き換えない（[「`pnpm` の導入」](../intro/install.md)） |

## `pnpm` がスクリプトに渡す環境変数

| 変数 | 内容 |
|---|---|
| `npm_package_name`、`npm_package_version` | `package.json` の `name` と `version` |
| `npm_lifecycle_event` | 実行中のスクリプトの名前 |
| `npm_lifecycle_script` | 実行中のスクリプトのコマンド |
| `npm_package_json` | `package.json` のパス |
| `npm_execpath` | 動いている pnpm のパス |
| `INIT_CWD` | pnpm を起動したディレクトリ |
| `PNPM_SCRIPT_SRC_DIR` | スクリプトを持つパッケージのディレクトリ |
| `PNPM_PACKAGE_NAME` | `pnpm exec` で動くコマンドに渡す、プロジェクトの名前（[「`pnpm exec`: 依存のコマンドを実行する」](../run/exec.md)） |

スクリプトに渡す変数の詳しいことは[「ライフサイクルスクリプト」](../run/lifecycle.md)にある。
