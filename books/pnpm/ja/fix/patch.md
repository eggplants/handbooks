# `pnpm patch`: 依存にパッチを当てる

`ms` は `"2 weeks"` を読めるが、`"1 fortnight"`（2 週間）は読めない。上流に修正を送ったが、リリースされるまで待てない。`node_modules` の中のファイルを直接書き換えるのは、ストアを壊すうえにインストールのたびに消えるので使えない（[「ストアとハードリンク」](../node-modules/store.md)）。`pnpm patch` は、依存の書き換えをパッチファイルとしてリポジトリに残し、インストールのたびに当てる。

```console
$ node days.mjs
undefined
```

## 書き換える場所を用意する

`pnpm patch` にパッケージとバージョンを渡すと、そのパッケージを書き換えてよい場所に展開する。

```console
$ pnpm patch ms@2.1.3
../../../../../../../..                  | Progress: resolved 0, reused 1, downloaded 0, added 0
Patch: You can now edit the package at:

  /home/alice/work/hello/node_modules/.pnpm_patches/ms@2.1.3

To commit your changes, run:

  pnpm patch-commit '/home/alice/work/hello/node_modules/.pnpm_patches/ms@2.1.3'
```

表示されたディレクトリの `index.js` を、ふだんのエディターで書き換える。この例では単位の正規表現に `fortnights?` を足し、`fortnight` の計算を書き加えた。

## パッチにして当てる

書き換えが済んだら、`pnpm patch-commit` にそのディレクトリを渡す。

```console
$ pnpm patch-commit node_modules/.pnpm_patches/ms@2.1.3
../../../../../../../..                  | Progress: resolved 0, reused 1, downloaded 0, added 0
✓ Lockfile passes supply-chain policies (verified 11s ago)
Packages: +2 -1
++-
Progress: resolved 2, reused 4, downloaded 0, added 2, done
Done in 24ms using pnpm v12.23.0
$ cat pnpm-workspace.yaml
patchedDependencies:
  ms@2.1.3: patches/ms@2.1.3.patch
$ node days.mjs
1209600000
```

pnpm は元のパッケージとの差分を `patches/ms@2.1.3.patch` に書き、`pnpm-workspace.yaml` の `patchedDependencies` に登録して、パッチを当てたパッケージを入れ直した。パッチは普通の diff の形をしている。

```console
$ cat patches/ms@2.1.3.patch
diff --git a/index.js b/index.js
index ea734fb73820316ed1c0f6a2f6e96dce0e3eb6f0..653852b86dad5e5a6f660de3062812114a0b563c 100644
--- a/index.js
+++ b/index.js
@@ -50,7 +50,7 @@ function parse(str) {
   if (str.length > 100) {
     return;
   }
-  var match = /^(-?(?:\d+)?\.?\d+) *(milliseconds?|msecs?|ms|seconds?|secs?|s|minutes?|mins?|m|hours?|hrs?|h|days?|d|weeks?|w|years?|yrs?|y)?$/i.exec(
+  var match = /^(-?(?:\d+)?\.?\d+) *(milliseconds?|msecs?|ms|seconds?|secs?|s|minutes?|mins?|m|hours?|hrs?|h|days?|d|weeks?|w|fortnights?|years?|yrs?|y)?$/i.exec(
     str
   );
   if (!match) {
@@ -65,6 +65,9 @@ function parse(str) {
     case 'yr':
     case 'y':
       return n * y;
+    case 'fortnights':
+    case 'fortnight':
+      return n * w * 2;
     case 'weeks':
     case 'week':
     case 'w':
```

`patches` ディレクトリ、`pnpm-workspace.yaml`、ロックファイルをコミットすれば、ほかの人の `pnpm install` でも同じパッチが当たる。

パッチは依存の木のどこにある `ms@2.1.3` にも当たる。この例では、`debug` が使う `ms` も書き換わっている。

## パッチを直す・外す

パッチを足し直したいときは、もう一度 `pnpm patch ms@2.1.3` を実行する。展開されたディレクトリには、いまのパッチが当たった状態のファイルが入っている。まっさらな状態から始めたいなら `--ignore-existing` を付ける。

パッチが要らなくなったら、`pnpm patch-remove ms@2.1.3` で外す。パッチファイルと `patchedDependencies` の項目が消える。

`patchedDependencies` のキーはバージョンを含むので、`ms` を別のバージョンに変えると、そのパッチは当たらなくなる。**当てる先のないパッチが残っていると、インストールは失敗する。** 次の例は `overrides` で `ms` を 2.1.2 にしたときのものである。

```console
$ pnpm install
✓ Lockfile passes supply-chain policies (verified 29ms ago)
Error: ERR_PNPM_UNUSED_PATCH

  × installing dependencies
  ╰─▶ The following patches were not used: ms@2.1.3
  help: Either remove them from "patchedDependencies" or update them to match packages in your dependencies.
```

新しいバージョンでも同じ修正が要るか確かめ、要るならパッチを作り直し、要らないなら `pnpm patch-remove` で外す。
