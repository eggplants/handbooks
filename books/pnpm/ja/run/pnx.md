# `pnx`: 入れずに一度だけ実行する

プロジェクトの雛形を作るコマンドや、一度試したいだけのツールのために、依存を増やしたくはない。`pnx` は、パッケージをレジストリから取ってきて一時的な場所に入れ、そのコマンドを実行する。npm の `npx` に当たり、`pnpm dlx` と `pnpx` も同じものである。

```console
$ pnx cowsay "hello from pnx"
.../mx6apsms-2til                        | Progress: resolved 0, reused 1, downloaded 0, added 0
Packages are hard linked from the content-addressable store to the virtual store.
  Content-addressable store is at: /home/alice/.local/share/pnpm/store/v11
  Virtual store is at:             .cache/pnpm/dlx/4aa7d720bdba50d7b54cce224a27eebf/mx6apsms-2til/node_modules/.pnpm
.../mx6apsms-2til                        | Progress: resolved 33, reused 32, downloaded 1, added 33, done

dependencies:
+ cowsay 1.6.0

 ________________
< hello from pnx >
 ----------------
        \   ^__^
         \  (oo)\_______
            (__)\       )\/\
                ||----w |
                ||     ||
Done in 151ms using pnpm v12.23.0
```

パッケージは `~/.cache/pnpm/dlx` の下に入り、ファイルはストアからリンクされる。プロジェクトの `package.json` や `node_modules` には何も書かない。同じコマンドを続けて実行すると、インストールを飛ばしてすぐに動く。

```console
$ pnx cowsay "again"
 _______
< again >
 -------
        \   ^__^
         \  (oo)\_______
            (__)\       )\/\
                ||----w |
                ||     ||
Done in 52ms using pnpm v12.23.0
```

`pnx` が入れたものは 1 日（`dlxCacheMaxAge` の既定は 1440 分）使い回され、それを過ぎると次の実行で入れ直される。

## バージョンとコマンドを選ぶ

パッケージ名のあとに `@` でバージョンやタグを付けられる（`pnx create-vue@latest my-app`）。パッケージ名とコマンド名が違うとき、またはパッケージが複数のコマンドを持つときは、`--package` でパッケージを指定し、コマンド名を続ける。

```console
$ pnx --package=typescript tsc --version
.../mx6aq10u-2tq6                        | Progress: resolved 0, reused 0, downloaded 1, added 0
Downloading @typescript/typescript-linux-x64@7.0.2: 0.00 B/9.66 MB
Packages are hard linked from the content-addressable store to the virtual store.
  Content-addressable store is at: /home/alice/.local/share/pnpm/store/v11
  Virtual store is at:             .cache/pnpm/dlx/d1e9c58664ada1a526495bef4fd156e4/mx6aq10u-2tq6/node_modules/.pnpm
.../mx6aq10u-2tq6                        | Progress: resolved 2, reused 0, downloaded 2, added 2, done

dependencies:
+ typescript 7.0.2

Version 7.0.2
Done in 806ms using pnpm v12.23.0
```

## ビルドスクリプトと安全のための設定

`pnx` で実行するパッケージそのもののビルドスクリプトは、既定で実行される。その依存のビルドスクリプトは端末なら実行してよいかを尋ね、端末でなければ実行しない。依存のビルドを前もって許すには、`--allow-build` に名前を渡す。

```console
$ pnx --allow-build=esbuild acme-bundler build
```

`pnx` は、カレントディレクトリのプロジェクトの `minimumReleaseAge` と `trustPolicy` を守る。公開されたばかりのバージョンは `pnpm install` と同じく選ばない（[「依存から身を守る」](../security/README.md)）。一方で、プロジェクトの `overrides` や `patchedDependencies` などは使わない。

## パッケージマネージャーと Node.js を動かす

`pnx` に `node`、`npm`、`yarn`、`bun` などの名前を渡すと、同じ名前の npm パッケージではなく、そのツールそのものを入れて動かす。`pnx node@22 --version` は Node.js 22 を、`pnx yarn@4 install` は Yarn 4 を動かす。
