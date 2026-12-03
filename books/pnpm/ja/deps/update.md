# `pnpm update`: 依存を新しくする

前に入れた `chalk` は 4.1.0 のままである。`package.json` には `"chalk": "^4.1.0"` とあり、レジストリには 4.1.2 と 6.0.1 が出ている。どこまで上げるかで、使うコマンドが変わる。

まず、どの依存に新しいバージョンがあるかを `pnpm outdated` で見る（[「`pnpm outdated`: 新しいバージョンが出た依存を探す」](../inspect/outdated.md)）。

```console
$ pnpm outdated
┌─────────┬─────────┬────────┐
│ Package │ Current │ Latest │
├─────────┼─────────┼────────┤
│ chalk   │ 4.1.0   │ 6.0.1  │
└─────────┴─────────┴────────┘
```

## 範囲の中で上げる

引数を付けない `pnpm update` は、すべての依存を `package.json` の範囲の中の最新に上げる。`^4.1.0` の範囲の最新は 4.1.2 である。

```console
$ pnpm update
✓ Lockfile passes supply-chain policies (verified 391ms ago)
Packages: +1 -1
+-
Progress: resolved 1, reused 8, downloaded 1, added 1, done

dependencies:
- chalk 4.1.0
+ chalk 4.1.2 (6.0.1 is available)

Done in 76ms using pnpm v12.23.0
$ git diff -U0 package.json
diff --git a/package.json b/package.json
index 1269602..dca2811 100644
--- a/package.json
+++ b/package.json
@@ -24 +24 @@
-    "chalk": "^4.1.0",
+    "chalk": "^4.1.2",
```

ロックファイルだけでなく、`package.json` の範囲の下限も 4.1.2 に上がる。`^` や `~` の種類は保たれる。`package.json` を書き換えたくなければ、`--no-save` を付ける。そのときはロックファイルだけが変わる。

```console
$ pnpm update --no-save
✓ Lockfile passes supply-chain policies (verified 933ms ago)
Packages: +1 -1
+-
Progress: resolved 1, reused 9, downloaded 0, added 1, done

dependencies:
- chalk 4.1.0
+ chalk 4.1.2 (6.0.1 is available)

Done in 20ms using pnpm v12.23.0
$ git diff --stat
 pnpm-lock.yaml | 8 ++++----
 1 file changed, 4 insertions(+), 4 deletions(-)
```

## `--latest`: 範囲を越えて上げる

`--latest`（`-L`）を付けると、範囲を無視して `latest` タグのバージョンに上げ、`package.json` の範囲もそれに合わせて書き換える。メジャーバージョンをまたぐので、上げる依存の名前を指定して一つずつ確かめるのが安全である。

```console
$ pnpm update --latest chalk
✓ Lockfile passes supply-chain policies (verified 567ms ago)
Packages: +2 -7
++-------
Progress: resolved 2, reused 1, downloaded 1, added 2, done

dependencies:
- chalk 4.1.0
+ chalk 6.0.1

Done in 157ms using pnpm v12.23.0
$ git diff -U0 package.json
diff --git a/package.json b/package.json
index 1269602..c8b71b8 100644
--- a/package.json
+++ b/package.json
@@ -24 +24 @@
-    "chalk": "^4.1.0",
+    "chalk": "^6.0.1",
```

`chalk` 6 は依存を持たないので、4.1.0 が連れてきたパッケージがまとめて消え、`Packages: +2 -7` になった。

## 決まったメジャーバージョンに上げる

`<名前>@<範囲>` を渡すと、その範囲の最新に上げる。`chalk@5` なら 5 系の最新である。

```console
$ pnpm update chalk@5
✓ Lockfile passes supply-chain policies (verified 723ms ago)
Packages: +1 -4
+----
Progress: resolved 1, reused 3, downloaded 1, added 1, done

dependencies:
- chalk 4.1.0
+ chalk 5.6.2 (6.0.1 is available)

Done in 149ms using pnpm v12.23.0
$ git diff -U0 package.json
diff --git a/package.json b/package.json
index 1269602..5bb2500 100644
--- a/package.json
+++ b/package.json
@@ -24 +24 @@
-    "chalk": "^4.1.0",
+    "chalk": "5",
```

**このとき `package.json` に書かれるのは、渡した範囲そのもの（`"5"`）である。** `--latest` のように `^5.6.2` とは書かない。`"5"` は 5 系のどれでも満たす範囲なので、意図した書き方でなければ `package.json` を直してから `pnpm install` する。

## 更新する依存を選ぶ

名前にはパターンが使える。`!` を付けると除外になる。シェルに解釈されないように引用符で囲む。

```console
$ pnpm update "@babel/*"
$ pnpm update "@babel/*" "!@babel/core"
```

`-i`（`--interactive`）を付けると、新しいバージョンのある依存が一覧になり、上げるものを端末で選べる。`--latest` と組み合わせれば、メジャーバージョンを上げる依存を一つずつ選べる。

| オプション | 内容 |
|---|---|
| `--latest`、`-L` | 範囲を無視して `latest` タグのバージョンに上げる |
| `--interactive`、`-i` | 上げる依存を端末で選ぶ |
| `--no-save` | `package.json` を書き換えず、ロックファイルだけを更新する |
| `--prod`、`-P` | `dependencies` と `optionalDependencies` だけを更新する |
| `--dev`、`-D` | `devDependencies` だけを更新する |
| `--tag <タグ>` | 指定したタグのバージョンに上げる |
| `--depth <数>` | 依存の木のどの深さまで更新するか。既定は制限なしで、`0` なら直接の依存だけ |

## 公開直後のバージョンには上がらない

`pnpm update` も `--latest` も、公開から `minimumReleaseAge`（既定は 1 日）たっていないバージョンは候補にしない。`latest` タグが付いたばかりのバージョンは、日数が過ぎるまで選ばれない（[「`minimumReleaseAge`: 公開直後のバージョンを避ける」](../security/release-age.md)）。
