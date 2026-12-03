# 設定の置き場所

pnpm 10 のころの記事を見ながら、`.npmrc` に `node-linker=hoisted` と書いたのに、`node_modules` が平らにならない。pnpm 11 から、設定の置き場所が変わったからである。pnpm 12 はプロジェクトの `.npmrc` の `node-linker` や `save-exact` を読まず、警告も出さない。

```console
$ cat .npmrc
save-exact=true
node-linker=hoisted
@acme:registry=https://npm.example.com/
//npm.example.com/:_authToken=${NPM_TOKEN}
$ pnpm config get saveExact
undefined
$ pnpm config get nodeLinker
undefined
```

pnpm 12 の設定は中身で二つに分かれる。

| 種類 | 置き場所 | 書き方 |
|---|---|---|
| レジストリの認証と証明書 | `.npmrc`、`auth.ini`、`~/.npmrc` | npm と同じ INI 形式（`//npm.example.com/:_authToken=...`） |
| それ以外のすべて | プロジェクトの `pnpm-workspace.yaml`、グローバルの `config.yaml` | YAML で、キーは camelCase（`nodeLinker: hoisted`） |

認証の設定を別にしているのは、トークンのような秘密をリポジトリにコミットしないためである。`package.json` の `pnpm` 欄も、もう読まれない（書いてあると警告が出る）。

## 優先順位

同じ設定を何か所にも書いたときは、次の順で前にあるものが勝つ。

![コマンドラインのオプション、環境変数、プロジェクトの pnpm-workspace.yaml、グローバルの config.yaml の順に優先される](../images/config-layers.svg)

1. コマンドラインのオプション（`--save-exact`、`--config.save-exact=true`）
2. 環境変数 `PNPM_CONFIG_<名前>`（`PNPM_CONFIG_SAVE_EXACT=true`）
3. プロジェクトの `pnpm-workspace.yaml`
4. グローバルの `config.yaml`（Linux では `~/.config/pnpm/config.yaml`）
5. 既定値

```console
$ pnpm config get minimumReleaseAge
2880
$ PNPM_CONFIG_MINIMUM_RELEASE_AGE=60 pnpm config get minimumReleaseAge
60
$ pnpm config get --global minimumReleaseAge
10080
```

この例ではグローバルの `config.yaml` に 10080、プロジェクトの `pnpm-workspace.yaml` に 2880 と書いてある。プロジェクトの値が勝ち、環境変数を付ければそれがさらに勝つ。`--global` を付けると、グローバルの値だけを見られる。

**npm の `npm_config_*` の環境変数は読まない。** CI の設定やシェルの設定で `npm_config_registry` のように設定していたものは、`pnpm_config_registry`（`PNPM_CONFIG_REGISTRY` でもよい）に書き換える。

## プロジェクトにしか書けない設定

`node_modules` の形を決める設定（`nodeLinker`、`hoistPattern`、`publicHoistPattern` など）や、ワークスペースの形を決める設定は、プロジェクトの `pnpm-workspace.yaml` にしか書けない。どのマシンでも同じ形でインストールされるようにするためである。逆に、ストアの場所（`storeDir`）やネットワークの設定のように、マシンごとに違ってよいものは、グローバルの `config.yaml` に書ける。

pnpm 10 から移るときは、`.npmrc` や `package.json` の `pnpm` 欄にある設定を `pnpm-workspace.yaml` に移す必要がある。手順は[「`npm` から移る」](../recipes/from-npm.md)と、pnpm の公式の移行ガイド（<https://pnpm.io/migration>）にある。
