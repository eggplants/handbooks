# `pnpm deploy`: 一つのプロジェクトを取り出す

`@acme/cli` をサーバーに置きたい。リポジトリをまるごと持っていけば動くが、ほかのアプリや開発ツールまで運ぶことになる。`@acme/cli` と、それが使うものだけを一つのディレクトリにまとめたい。

`pnpm deploy` は、選んだ一つのプロジェクトのファイルを指定したディレクトリに写し、その依存を、ワークスペースのパッケージも含めて、そのディレクトリの `node_modules` に入れる。`--filter` で一つだけを選び、本番に要らない `devDependencies` は `--prod` で外す。

```console
$ pnpm --filter @acme/cli --prod deploy ~/deploy/cli
? Verifying lockfile at ../deploy/cli/pnpm-lock.yaml against supply-chain policies (0/4 entries)...
Packages are hard linked from the content-addressable store to the virtual store.
  Content-addressable store is at: /home/alice/.local/share/pnpm/store/v11
  Virtual store is at:             ../deploy/cli/node_modules/.pnpm
✓ Lockfile at ../deploy/cli/pnpm-lock.yaml passes supply-chain policies (4/4 entries in 54ms)
../deploy/cli                            | Progress: resolved 4, reused 2, downloaded 0, added 4, done
Done in 68ms using pnpm v12.23.0
$ ls -A ~/deploy/cli
index.js
node_modules
package.json
pnpm-lock.yaml
pnpm-workspace.yaml
$ ls ~/deploy/cli/node_modules ~/deploy/cli/node_modules/@acme
/home/alice/deploy/cli/node_modules:
@acme
debug

/home/alice/deploy/cli/node_modules/@acme:
greet
logger
$ cd ~/deploy/cli && node index.js bob
[acme] hello, bob
```

ワークスペースの `@acme/greet` と `@acme/logger` はシンボリックリンクではなく、ファイルを写したパッケージとして `node_modules` に入る。取り出したディレクトリは、ワークスペースから切り離しても動く。

取り出す先は空のディレクトリでなければならない。中身のあるディレクトリに上書きするなら `--force` を付ける。ビルドが必要なプロジェクトは、先にワークスペースでビルドしてから取り出す。

**取り出したディレクトリの中で `pnpm install` をやり直すと、元のワークスペースのパッケージを探しに行く。** 取り出した `package.json` には、ワークスペースの依存が `"@acme/greet@file:///home/alice/acme/packages/greet"` のように元の場所の絶対パスで書かれているからである。元のワークスペースがない場所で試すと、インストールは失敗する。

```console
$ pnpm install --frozen-lockfile
? Verifying lockfile against supply-chain policies (0/4 entries)...
✓ Lockfile passes supply-chain policies (4/4 entries in 56ms)
Lockfile is up to date, resolution step is skipped
Error: ERR_PNPM_FS_PACKLIST_IO

  × installing dependencies
  ╰─▶ I/O error while computing packlist for /home/alice/acme/packages/logger: No such file or directory (os error 2)
```

取り出したディレクトリは、`node_modules` ごと運ぶものとして扱う。Docker のイメージを作るときの使い方は[「Docker イメージを作る」](../recipes/docker.md)で説明する。
