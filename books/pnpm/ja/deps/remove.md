# `pnpm remove`: 依存を外す

使わなくなった依存は `pnpm remove` で外す。`package.json` から消し、ロックファイルからも消し、`node_modules` からも取り除く。`rm`、`uninstall`、`un` という別名もある。

```console
$ pnpm remove chalk
✓ Lockfile passes supply-chain policies (verified 11s ago)
Packages: -4
----
Progress: resolved 0, reused 3, downloaded 0, added 0, done

dependencies:
- chalk 4.1.0

Done in 13ms using pnpm v12.23.0
$ git diff -U0 package.json
diff --git a/package.json b/package.json
index 1269602..8bb5029 100644
--- a/package.json
+++ b/package.json
@@ -24 +23,0 @@
-    "chalk": "^4.1.0",
```

`chalk` だけが使っていた依存も、`node_modules` からいっしょに消える。どの欄（`dependencies`、`devDependencies` など）に書いてあっても、名前だけで外せる。

`package.json` にない名前を渡すとエラーになり、外せる依存の一覧が表示される。

```console
$ pnpm remove nosuch
Error: ERR_PNPM_CANNOT_REMOVE_MISSING_DEPS

  × removing a package
  ╰─▶ Cannot remove 'nosuch': no such dependency found
  help: Available dependencies: prettier, debug
```

## パターンでまとめて外す

名前には `*` を使ったパターンが書け、`!` を付けると除外になる。`devDependencies` に `@types/node` と `@types/debug` を入れたプロジェクトで、`@types/node` だけを残して、ほかの `@types/*` を外すなら次のようにする。シェルに解釈されないように引用符で囲む。

```console
$ pnpm remove "@types/*" "!@types/node"
? Verifying lockfile against supply-chain policies (0/11 entries)...
✓ Lockfile passes supply-chain policies (11/11 entries in 75ms)
Lockfile is up to date, resolution step is skipped
Packages: -2
--

devDependencies:
- @types/debug 4.1.13

Done in 88ms using pnpm v12.23.0
$ grep -A4 devDependencies package.json
  "devDependencies": {
    "@types/node": "^26.6.10",
    "prettier": "^3.10.1"
  }
}
```

ストアからは消えない。どのプロジェクトからも使われなくなったパッケージをストアから消すには、`pnpm store prune` を実行する（[「ストアとハードリンク」](../node-modules/store.md)）。
