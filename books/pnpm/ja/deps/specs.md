# バージョンの指定と取得元

`pnpm add` に名前だけを渡すと、npm レジストリの `latest` タグのバージョンが入り、`package.json` には `^` 付きで書かれる。名前のあとに `@` を付ければ、バージョン、範囲、タグを指定できる。

| 書き方 | 入るもの |
|---|---|
| `pnpm add ms` | `latest` タグのバージョン |
| `pnpm add ms@2` | 2 系の最新 |
| `pnpm add ms@2.1.3` | 2.1.3 |
| `pnpm add ms@"^2.0.0"` | 範囲の中の最新 |
| `pnpm add ms@beta` | `beta` タグのバージョン |

どの書き方でも、公開から `minimumReleaseAge` の日数がたっていないバージョンは選ばれない（[「`minimumReleaseAge`: 公開直後のバージョンを避ける」](../security/release-age.md)）。

`ms@2` のように範囲で指定しても、`package.json` には選ばれたバージョンが `^` 付きで書かれる。

```console
$ pnpm add ms@2
✓ Lockfile passes supply-chain policies (verified 4m ago)
Lockfile is up to date, resolution step is skipped
Already up to date

dependencies:
+ ms 2.1.3

Done in 12ms using pnpm v12.23.0
```

この例では、`package.json` に `"ms": "^2.1.3"` が加わる。

## `-E`: `^` を付けずに書く

`-E`（`--save-exact`）を付けると、範囲ではなくバージョンそのものを書く。

```console
$ pnpm add -E picocolors
✓ Lockfile passes supply-chain policies (verified 4m ago)
Packages: +1
+
Progress: resolved 1, reused 1, downloaded 1, added 1, done

dependencies:
+ picocolors 1.1.1

Done in 128ms using pnpm v12.23.0
```

`package.json` には `"picocolors": "1.1.1"` と書かれる。いつも `-E` の書き方にしたいなら、`pnpm-workspace.yaml` に `saveExact: true` と書く。`^` の代わりに `~`（パッチバージョンだけを上げる範囲）を使いたいなら、`savePrefix: "~"` と書く。

## `npm:`: 別の名前で入れる

`<別名>@npm:<パッケージ>@<バージョン>` と書くと、パッケージを別の名前で入れられる。同じパッケージの二つのメジャーバージョンを並べて使いたいときや、フォークしたパッケージを元の名前で読ませたいときに使う。

```console
$ pnpm add ms-legacy@npm:ms@2.0.0
✓ Lockfile passes supply-chain policies (verified 22ms ago)
Packages: +1
+
Progress: resolved 1, reused 1, downloaded 1, added 1, done

dependencies:
+ ms-legacy <- ms 2.0.0 (2.1.3 is available)

Done in 64ms using pnpm v12.23.0
```

`package.json` には `"ms-legacy": "npm:ms@2.0.0"` と書かれ、コードからは `import ms from "ms-legacy"` で読める。

## `jsr:`: JSR のパッケージを入れる

JSR（<https://jsr.io>）のパッケージは、`jsr:` を前に付けて指定する。

```console
$ pnpm add jsr:@std/path@1
✓ Lockfile passes supply-chain policies (verified 300ms ago)
Packages: +2
++
Progress: resolved 2, reused 1, downloaded 2, added 2, done

dependencies:
+ @std/path <- @jsr/std__path 1.1.6

Done in 535ms using pnpm v12.23.0
```

`package.json` には `"@std/path": "jsr:^1.1.6"` と書かれる。JSR は npm と互換のレジストリでパッケージを `@jsr/<スコープ>__<名前>` という名前でも配っていて、pnpm はそれを `@std/path` という名前で入れる。

## Git のリポジトリ

GitHub のリポジトリは `github:<オーナー>/<リポジトリ>` で指定する。`#` のあとにタグ、ブランチ、コミットを書ける。

```console
$ pnpm add github:debug-js/debug#4.4.3
[WARN] Replaced "debug" ("^4.4.3") with "github:debug-js/debug#4.4.3" from a different source.
✓ Lockfile passes supply-chain policies (verified 6m ago)
Packages: +1 -1
+-
Progress: resolved 1, reused 2, downloaded 0, added 1, done
Done in 2.1s using pnpm v12.23.0
$ grep debug package.json
    "debug": "github:debug-js/debug#4.4.3"
```

すでにレジストリから入れていた `debug` を、Git の `debug` に置き換えたので、1 行目の警告が出た。`gitlab:`、`bitbucket:` も同じように書ける。そのほかのホストは `git+https://` や `git+ssh://` で始まる URL で指定する。

GitHub、GitLab、Bitbucket のリポジトリは、どの書き方で指定しても HTTPS の URL として解決され、ロックファイルに SSH の URL は記録されない。非公開のリポジトリを SSH で取りたいときは、プロジェクトではなくマシンの Git で URL を書き換える。

```console
$ git config --global url."git@github.com:".insteadOf https://github.com/
```

pnpm は Git の操作を `git` コマンドに任せるので、この書き換えがそのまま効く。

## ローカルのディレクトリ

隣のディレクトリで開発しているパッケージを使うときは、パスを渡す。パスをそのまま渡すと `link:` として記録され、`node_modules` にはそのディレクトリへのシンボリックリンクが置かれる。元のディレクトリで書き換えた内容が、すぐにプロジェクトから見える。

```console
$ pnpm add ../greet
✓ Lockfile passes supply-chain policies (verified 6m ago)
Already up to date
Progress: resolved 0, reused 1, downloaded 0, added 0, done

dependencies:
+ greet <- ../greet

Done in 12ms using pnpm v12.23.0
$ ls -l node_modules/greet
lrwxrwxrwx 1 alice alice 11 Dec  3 00:37 node_modules/greet -> ../../greet
```

`file:` を付けると、pnpm はディレクトリをパッケージとして仮想ストアに取り込み、その依存も入れる。npm レジストリから入れたパッケージと同じ扱いになるが、元のディレクトリの変更は `pnpm install` するまで反映されない。

```console
$ pnpm add file:../greet
[WARN] Replaced "greet" ("link:../greet") with "file:../greet" from a different source.
✓ Lockfile passes supply-chain policies (verified 28ms ago)
Packages: +1
+
Progress: resolved 1, reused 1, downloaded 0, added 1, done

dependencies:
- greet 0.1.0
+ greet file:../greet

Done in 13ms using pnpm v12.23.0
$ ls -l node_modules/greet
lrwxrwxrwx 1 alice alice 44 Dec  3 00:37 node_modules/greet -> .pnpm/greet@file+..+greet/node_modules/greet
```

`.tgz` のファイルのパスや、`https://` で始まる tarball の URL も渡せる。

## 依存の依存に Git や URL を許さない

Git のリポジトリや tarball の URL は、レジストリと違って、中身が後から差し替えられても気づきにくい。pnpm は既定で、直接の依存にはこうした取得元を許し、依存の依存には許さない（`blockExoticSubdeps: true`）。次の `exotic` は `dependencies` に `"debug": "github:debug-js/debug#4.4.3"` と書いたパッケージである。これを依存に足すと、インストールは失敗する。

```console
$ pnpm add file:../exotic
✓ Lockfile passes supply-chain policies (verified 1m ago)
Error: ERR_PNPM_EXOTIC_SUBDEP

  × adding a new package
  ╰─▶ Failed to resolve dependency tree: Exotic dependency "debug" (resolved via git-repository) is not allowed in subdependencies when blockExoticSubdeps is enabled
```

依存の側が Git の URL を使うのをやめるまで、`overrides` でレジストリのバージョンに差し替えるのが手早い（[「`overrides`: 依存のバージョンを差し替える」](../fix/overrides.md)）。
