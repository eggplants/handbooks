# ライフサイクルスクリプト

`build` の前に古い成果物を消し、あとで後片付けをしたい。npm と同じく、pnpm も `pre` と `post` を付けた名前のスクリプトを前後に実行する。`build` の前後に `prebuild` と `postbuild` を書いたプロジェクトで、`pnpm build` を実行する。

```json
    "prebuild": "echo clean dist",
    "build": "echo build $npm_package_name@$npm_package_version",
    "postbuild": "echo build done",
```

```console
$ pnpm build
$ echo clean dist
clean dist
$ echo build $npm_package_name@$npm_package_version
build hello@1.0.0
$ echo build done
build done
```

`pre` と `post` を実行させたくなければ、`pnpm-workspace.yaml` に `enablePrePostScripts: false` と書く。そのときは `build` だけが動く。

```console
$ pnpm build
$ echo build $npm_package_name@$npm_package_version
build hello@1.0.0
```

## インストールのときに動くスクリプト

`pnpm install` は、プロジェクト自身の `package.json` に書いたスクリプトのうち、`preinstall`、`install`、`postinstall`、`preprepare`、`prepare`、`postprepare` をこの順に実行する。`--prod` を付けたときや、パッケージを指定して入れるときは、`preinstall`、`install`、`postinstall` だけを実行する。

```console
$ pnpm install --force
✓ Lockfile passes supply-chain policies (verified 6m ago)
Lockfile is up to date, resolution step is skipped
Packages: +9
+++++++++
Progress: resolved 9, reused 9, downloaded 0, added 9, done
. postinstall$ echo postinstall in $INIT_CWD
. postinstall: postinstall in /home/alice/work/hello
. postinstall: Done
. prepare$ echo prepare: $npm_lifecycle_event
. prepare: prepare: prepare
. prepare: Done
Done in 16ms using pnpm v12.23.0
```

行頭の `.` はスクリプトを実行したパッケージの場所で、ここではプロジェクトのルートを指す。プロジェクト自身のスクリプトは自分で書いたものなので、許可なしに実行される。依存のパッケージの `postinstall` などは別の扱いで、許可したものしか実行しない（[「`allowBuilds`: 依存のビルドスクリプトを許可する」](../security/builds.md)）。

`pnpm:devPreinstall` という名前のスクリプトは、ルートのプロジェクトで `pnpm install` したときに、依存を入れる前に実行される。依存として入れられたときには実行されない。

## スクリプトに渡る環境変数

スクリプトの中では、npm と同じ名前の環境変数がいくつか使える。

| 変数 | 内容 |
|---|---|
| `npm_package_name`、`npm_package_version` | `package.json` の `name` と `version` |
| `npm_lifecycle_event` | 実行中のスクリプトの名前（`postinstall` など） |
| `npm_lifecycle_script` | 実行中のスクリプトのコマンド |
| `npm_package_json` | `package.json` のパス |
| `INIT_CWD` | pnpm を起動したディレクトリ |
| `PNPM_SCRIPT_SRC_DIR` | スクリプトを持つパッケージのディレクトリ |
| `npm_execpath` | 動いている pnpm のパス |

**npm と違い、pnpm は設定を `npm_config_*` の環境変数としてスクリプトに渡さない。** npm の設定を環境変数から読むスクリプトやビルドツールは、pnpm の下では値を受け取れない。必要なら、`npm_config_target_arch=x64 pnpm install` のように、自分で環境変数を設定する。

## 名前が `.` で始まるスクリプト

名前が `.` で始まるスクリプトは隠しスクリプトになる。`pnpm run` の一覧に出ず、直接は実行できない。ほかのスクリプトの中から呼ぶ部品に使う。次の例は `.helper` と、それを呼ぶ `uses-helper` を書いたプロジェクトである。

```json
    ".helper": "echo hidden",
    "uses-helper": "pnpm run .helper"
```

```console
$ pnpm run .helper
Error: ERR_PNPM_HIDDEN_SCRIPT

  × Script ".helper" is hidden and cannot be run directly
  help: Scripts starting with "." are hidden and can only be called from other scripts.
$ pnpm uses-helper
$ pnpm run .helper
$ echo hidden
hidden
```
