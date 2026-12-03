# `catalog:`: バージョンを一か所で決める

`@acme/cli` と `@acme/web` はどちらも `debug` を `^4.4.3` で使っている。いまはそろっているが、片方だけを上げると、ワークスペースの中に二つのバージョンが入る。プロジェクトが十を超えると、どれがどのバージョンかを追うのも手間になる。

カタログは依存のバージョンの範囲を `pnpm-workspace.yaml` に一度だけ書き、各プロジェクトの `package.json` からは `catalog:` で参照する仕組みである。

![pnpm-workspace.yaml のカタログに debug の範囲を一度だけ書き、各プロジェクトは catalog: で参照する](../images/catalogs.svg)

## いまの依存をカタログに移す

`pnpm catalog migrate` は、すべてのプロジェクトで同じ範囲で書かれている依存を、カタログに移す。

```console
$ pnpm catalog migrate
Moved 1 dependency to the default catalog. Run `pnpm install` to update the lockfile.
$ cat pnpm-workspace.yaml
packages:
  - packages/*
  - apps/*
catalog:
  debug: ^4.4.3
$ git diff apps/web/package.json
diff --git a/apps/web/package.json b/apps/web/package.json
index b673cea..9bacca9 100644
--- a/apps/web/package.json
+++ b/apps/web/package.json
@@ -10,6 +10,6 @@
   },
   "dependencies": {
     "@acme/greet": "workspace:*",
-    "debug": "^4.4.3"
+    "debug": "catalog:"
   }
 }
```

プロジェクトによって範囲が違う依存は移さず、一覧に挙げるだけにとどめる。そろえるかどうかは自分で決める。ロックファイルは変わらないので、最後に `pnpm install` を実行する。

## カタログに書きながら足す

新しい依存を足すときに `--save-catalog` を付けると、範囲をカタログに書き、`package.json` には `catalog:` と書く。

```console
$ pnpm --filter @acme/cli add --save-catalog picocolors
✓ Lockfile passes supply-chain policies (verified 5s ago)
Packages: +1
+
Progress: resolved 1, reused 1, downloaded 0, added 1, done

dependencies:
+ picocolors 1.1.1  apps/cli

Done in 16ms using pnpm v12.23.0
$ cat pnpm-workspace.yaml
packages:
  - packages/*
  - apps/*
catalog:
  debug: ^4.4.3
  picocolors: ^1.1.1
$ grep picocolors apps/cli/package.json
    "picocolors": "catalog:"
```

`pnpm update` で上げると、`package.json` の `catalog:` はそのままで、カタログの範囲が書き換わる。すべてのプロジェクトの `debug` を一度に上げられ、プロジェクトごとの `package.json` に差分が出ない。

## 名前の付いたカタログ

メジャーバージョンの移行期など、同じ依存の二つの範囲を並べたいときは、`catalogs` に名前を付けたカタログを書く。

```yaml
catalog:
  react: ^19.0.0
catalogs:
  react18:
    react: ^18.3.1
```

`package.json` では `"react": "catalog:react18"` のように名前を付けて参照する。名前のない `catalog:` は `catalog` に書いた既定のカタログを指す。

## 公開するとき

`pnpm pack` や `pnpm publish` は `catalog:` をカタログの範囲に書き換えてからパッケージを作る。`"debug": "catalog:"` は `"debug": "^4.4.3"` になるので、ワークスペースの外の人も、公開されたパッケージをそのまま入れられる。

カタログは `pnx` でも使える。`pnx shx@catalog:` は、カタログに書いた範囲の `shx` を実行する。
