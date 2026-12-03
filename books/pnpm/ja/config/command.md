# `pnpm config`: 設定を読み書きする

設定ファイルを手で書いてもよいが、`pnpm config` を使えば、どのファイルに書けばよいかを pnpm が判断し、書けないところに書こうとすれば止めてくれる。

## 値を読む

`pnpm config get <名前>` は、いま効いている値を表示する。プロジェクトの中で実行すれば、プロジェクトの設定も反映される。

```console
$ pnpm config get minimumReleaseAge
10080
$ pnpm config get globalconfig
/home/alice/.config/pnpm/config.yaml
$ cat ~/.config/pnpm/config.yaml
minimumReleaseAge: 10080
updateNotifier: false
```

`globalconfig` を渡すと、グローバルの `config.yaml` の場所が分かる。`pnpm config list` は、効いているすべての設定を JSON で表示する。トークンやパスワードは伏せて表示される。

名前には `allowBuilds.esbuild` や `catalog.debug` のように、`.` でつないだ道筋も書ける。

## 値を書く

`pnpm config set` は、既定ではグローバルの `config.yaml` に書く。プロジェクトの `pnpm-workspace.yaml` に書くなら `--location=project` を付ける。

```console
$ pnpm config set --location=project minimumReleaseAge 2880
$ cat pnpm-workspace.yaml
minimumReleaseAge: 2880
$ pnpm config get minimumReleaseAge
2880
```

名前は `save-exact` のような kebab-case で渡してもよく、ファイルには camelCase で書かれる。

```console
$ pnpm config set --global save-exact true
$ cat ~/.config/pnpm/config.yaml
minimumReleaseAge: 10080
saveExact: true
updateNotifier: false
```

プロジェクトにしか書けない設定をグローバルに書こうとすると、エラーになる。

```console
$ pnpm config set --global node-linker hoisted
Error: ERR_PNPM_CONFIG_SET_UNSUPPORTED_YAML_CONFIG_KEY

  × The key "node-linker" isn't supported by the global config.yaml file
  help: Try setting them instead to the local pnpm-workspace.yaml file
```

配列やオブジェクトを書くには、`--json` を付けて値を JSON で渡す。

```console
$ pnpm config set --location=project --json allowBuilds '{"esbuild": true}'
```

`pnpm config delete <名前>` は設定を消す。グローバルの設定を消すなら `--global` を付ける。

## 短い形

`pnpm get` と `pnpm set` は `pnpm config get` と `pnpm config set` の短い形である。

| コマンド | 内容 |
|---|---|
| `pnpm config get <名前>` | いま効いている値を表示する |
| `pnpm config get --global <名前>` | グローバルの値だけを表示する |
| `pnpm config set <名前> <値>` | グローバルの `config.yaml` に書く |
| `pnpm config set --location=project <名前> <値>` | プロジェクトの `pnpm-workspace.yaml` に書く |
| `pnpm config delete <名前>` | 設定を消す |
| `pnpm config list` | すべての設定を JSON で表示する |
