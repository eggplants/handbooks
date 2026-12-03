# `workspace:`: ワークスペースのパッケージに依存する

`@acme/cli` から `@acme/greet` を使いたい。ワークスペースの中にあるからといって、`pnpm add @acme/greet` と打つと、pnpm は npm レジストリを探しに行く。

```console
$ pnpm --filter @acme/cli add @acme/greet @acme/logger
Error: ERR_PNPM_PACKAGE_MANAGER_ADD_RESOLVE_LATEST

  × adding a new package
  ╰─▶ Failed to resolve the latest version of @acme/greet: Failed to fetch metadata from https://registry.npmjs.org/@acme%2Fgreet: HTTP status client error (404 Not Found)
```

`--filter @acme/cli` は、`@acme/cli` のプロジェクトでコマンドを実行するという意味である（[「`--filter` / `-r`: 対象のプロジェクトを選ぶ」](filter.md)）。`apps/cli` に `cd` して `pnpm add` しても同じになる。

ワークスペースのパッケージを足すには、`--workspace` を付ける。

```console
$ pnpm --filter @acme/cli add --workspace @acme/greet @acme/logger
Already up to date

dependencies:
+ @acme/greet <- packages/greet  apps/cli
+ @acme/logger <- packages/logger  apps/cli

Done in 11ms using pnpm v12.23.0
$ cat apps/cli/package.json
{
  "name": "@acme/cli",
  "version": "1.0.0",
  "type": "module",
  "exports": "./index.js",
  "scripts": {
    "build": "echo building @acme/cli",
    "test": "echo testing @acme/cli"
  },
  "dependencies": {
    "@acme/greet": "workspace:*",
    "@acme/logger": "workspace:*"
  }
}
```

`package.json` にはバージョンの代わりに `workspace:*` と書かれた。`node_modules` にはワークスペースの中のディレクトリへのシンボリックリンクが置かれる。

```console
$ ls -l apps/cli/node_modules/@acme
total 0
lrwxrwxrwx 1 alice alice 26 Dec  3 00:50 greet -> ../../../../packages/greet
lrwxrwxrwx 1 alice alice 27 Dec  3 00:50 logger -> ../../../../packages/logger
```

`packages/greet` を書き換えれば、`@acme/cli` からはすぐにその変更が見える。ビルドもインストールもやり直す必要はない。

`--workspace` を使わずに、`"@acme/greet@workspace:*"` のように `workspace:` を付けた形で渡してもよい。

```console
$ pnpm --filter @acme/web add "@acme/greet@workspace:*"
Already up to date

dependencies:
+ @acme/greet <- packages/greet  apps/web

Done in 12ms using pnpm v12.23.0
```

## `workspace:` の書き方

`workspace:` を付けた依存は、ワークスペースの中のパッケージにしか解決されない。同じ名前のパッケージがレジストリにあっても使わず、ワークスペースに見つからなければエラーにする。

| 書き方 | 意味 | 公開するときの書き換え（1.5.0 のとき） |
|---|---|---|
| `workspace:*` | どのバージョンでもよい | `1.5.0` |
| `workspace:^` | `^` の範囲 | `^1.5.0` |
| `workspace:~` | `~` の範囲 | `~1.5.0` |
| `workspace:^1.5.0` | 範囲をそのまま書く | `^1.5.0` |
| `workspace:../greet` | パスで指定する | `1.5.0` |

`pnpm pack` や `pnpm publish` でパッケージを公開するときは、`workspace:` の付いたバージョンを、そのときのワークスペースのバージョンをもとにした普通のバージョンや範囲に書き換える。ワークスペースの外の人も、公開されたパッケージをそのまま入れられる。

## `workspace:` を書かずにリンクする

`pnpm-workspace.yaml` に `linkWorkspacePackages: true` と書くと、`workspace:` を付けていない依存でも、ワークスペースの中に範囲を満たすパッケージがあればリンクする。範囲を満たさなければレジストリから入れる。どちらになるかがバージョンの番号しだいで変わるので、ワークスペースのパッケージには `workspace:` を書いておくほうが、何が入るかがはっきりする。
