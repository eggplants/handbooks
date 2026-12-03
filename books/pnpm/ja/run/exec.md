# `pnpm exec`: 依存のコマンドを実行する

`prettier` を `devDependencies` に入れても、シェルで `prettier` と打つと「command not found」になる。コマンドの実体はプロジェクトの `node_modules/.bin` にあり、そこは PATH に入っていないからである。`pnpm exec` は、`node_modules/.bin` を PATH の先頭に足してからコマンドを実行する。

```console
$ pnpm exec prettier --check src
Checking formatting...
All matched files use Prettier code style!
```

npm の `npx prettier` に当たるが、`pnpm exec` は `node_modules/.bin` と PATH からしかコマンドを探さない。見つからなくても、レジストリから取ってきたりはしない。

```console
$ pnpm exec nosuchcmd
Error: ERR_PNPM_RECURSIVE_EXEC_FIRST_FAIL

  × Command "nosuchcmd" not found
```

コマンド名のあとに書いたものは、すべてそのコマンドの引数になる。pnpm 自身のオプションはコマンド名より前に置く。

## `exec` を省く

コマンド名が pnpm のコマンドやスクリプトの名前とぶつからなければ、`exec` は省ける。

```console
$ pnpm prettier --version
3.10.1
```

## 環境変数と PATH

`pnpm exec` で動くコマンドには、環境変数 `PNPM_PACKAGE_NAME` にプロジェクトの名前が入る。PATH の先頭には、プロジェクトの `node_modules/.bin` がある。

```console
$ pnpm exec sh -c "echo \$PNPM_PACKAGE_NAME; which prettier"
hello
/home/alice/hello/node_modules/.bin/prettier
```

シェルの構文をそのまま渡したいなら、`-c`（`--shell-mode`）を付ける。コマンドの文字列がシェルで実行される。

```console
$ pnpm exec -c "echo \$PNPM_PACKAGE_NAME"
hello
```

ワークスペースでは `-r` を付けるとすべてのプロジェクトで同じコマンドを実行できる（[「`--filter` / `-r`: 対象のプロジェクトを選ぶ」](../workspace/filter.md)）。
