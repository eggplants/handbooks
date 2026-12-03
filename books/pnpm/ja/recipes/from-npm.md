# `npm` から移る

npm で育ててきた `legacy-app` を pnpm に移したい。依存のバージョンはいまの `package-lock.json` と同じものを使いたい。

```json
{
  "name": "legacy-app",
  "version": "1.0.0",
  "private": true,
  "scripts": {
    "start": "node index.js",
    "lint": "npm run format:check",
    "format:check": "prettier --check index.js"
  },
  "dependencies": {
    "chalk": "^4.1.0",
    "debug": "^4.3.0"
  },
  "devDependencies": {
    "prettier": "^3.0.0"
  }
}
```

## ロックファイルを移す

`pnpm import` は、`package-lock.json`（または `yarn.lock`、`npm-shrinkwrap.json`）を読み、そこに記録されたバージョンをなるべく使って `pnpm-lock.yaml` を作る。

```console
$ pnpm import
Done in 8ms using pnpm v12.23.0
$ grep -A2 -E "^      (chalk|debug|prettier):" pnpm-lock.yaml
      chalk:
        specifier: ^4.1.0
        version: 4.1.2
      debug:
        specifier: ^4.3.0
        version: 4.4.3(supports-color@7.2.0)
--
      prettier:
        specifier: ^3.0.0
        version: 3.10.1
```

`package-lock.json` にあった `chalk` 4.1.2 が、そのまま記録された。npm の `node_modules` と `package-lock.json` を消して、pnpm で入れ直す。

```console
$ rm -rf node_modules package-lock.json
$ pnpm install
✓ Lockfile passes supply-chain policies (verified 32ms ago)
Lockfile is up to date, resolution step is skipped
Packages are hard linked from the content-addressable store to the virtual store.
  Content-addressable store is at: /home/alice/.local/share/pnpm/store/v11
  Virtual store is at:             node_modules/.pnpm
Packages: +9
+++++++++
Progress: resolved 9, reused 9, downloaded 0, added 9, done

dependencies:
+ chalk 4.1.2
+ debug 4.4.3

devDependencies:
+ prettier 3.10.1

Done in 13ms using pnpm v12.23.0
```

## 動かなくなったところを直す

移したあとに最初に出会いやすいのは、宣言していない依存を読んでいたコードである。`legacy-app` の `index.js` は `package.json` に書いていない `ms` を `require` していた。npm の平らな `node_modules` では、`debug` が連れてきた `ms` が読めていた。

```js
const chalk = require("chalk");
const ms = require("ms");

console.log(chalk.green(`timeout: ${ms(90000)}`));
```

```console
$ pnpm start
$ node index.js
node:internal/modules/cjs/loader:1568
  throw err;
  ^

Error: Cannot find module 'ms'
Require stack:
- /home/alice/legacy-app/index.js
    at Module._resolveFilename (node:internal/modules/cjs/loader:1564:15)
    at wrapResolveFilename (node:internal/modules/cjs/loader:1118:27)
    at defaultResolveImplForCJSLoading (node:internal/modules/cjs/loader:1142:10)
    at resolveForCJSWithHooks (node:internal/modules/cjs/loader:1169:12)
    at Module._load (node:internal/modules/cjs/loader:1341:5)
    at wrapModuleLoad (node:internal/modules/cjs/loader:261:19)
    at Module.require (node:internal/modules/cjs/loader:1674:12)
    at require (node:internal/modules/helpers:157:16)
    at Object.<anonymous> (/home/alice/legacy-app/index.js:2:12)
    at Module._compile (node:internal/modules/cjs/loader:1929:14) {
  code: 'MODULE_NOT_FOUND',
  requireStack: [
    '/home/alice/legacy-app/index.js'
  ]
}

Node.js v24.22.2
[ELIFECYCLE] Command failed with exit code 1.
```

使っている依存を `package.json` に書けば直る。

```console
$ pnpm add ms
? Verifying lockfile against supply-chain policies (0/9 entries)...
✓ Lockfile passes supply-chain policies (9/9 entries in 68ms)
Lockfile is up to date, resolution step is skipped
Already up to date

dependencies:
+ ms 2.1.3

Done in 83ms using pnpm v12.23.0
$ pnpm start
$ node index.js
timeout: 2m
```

自分のコードではなく、依存のパッケージが宣言していない依存を読んでいて動かないときは、`packageExtensions` で補う（[「`packageExtensions`: 依存の `package.json` を補う」](../fix/package-extensions.md)）。ツールがプラグインを `node_modules` の直下から探すなら、`publicHoistPattern` で出す（[「宣言していない依存は読めない」](../node-modules/strict.md)）。

依存のビルドスクリプトにも出会う。npm では黙って実行されていたものが、pnpm では許可を求めてインストールが止まる。中身を確かめて、要るものだけを `pnpm approve-builds` で許可する（[「`allowBuilds`: 依存のビルドスクリプトを許可する」](../security/builds.md)）。

## `pnpm` のバージョンを固定する

`pnpm import` は、pnpm のバージョンを `package.json` に書かない。`package.json` に `packageManager` を書き足して `pnpm install` すると、ロックファイルにも記録される。

```console
$ pnpm install
Already up to date
Done in 3ms using pnpm v12.23.0
$ head -n 12 pnpm-lock.yaml
---
lockfileVersion: '9.0'

importers:

  .:
    configDependencies: {}
    packageManagerDependencies:
      pnpm:
        specifier: 12.23.0
        version: 12.23.0
$ git diff package.json
diff --git a/package.json b/package.json
index 26581c5..f4f31b8 100644
--- a/package.json
+++ b/package.json
@@ -9,9 +9,11 @@
   },
   "dependencies": {
     "chalk": "^4.1.0",
-    "debug": "^4.3.0"
+    "debug": "^4.3.0",
+    "ms": "^2.1.3"
   },
   "devDependencies": {
     "prettier": "^3.0.0"
-  }
+  },
+  "packageManager": "pnpm@12.23.0"
 }
```

**`pnpm add pnpm@12.23.0` では固定にならない。** `yarn` や `npm` と違い、`pnpm` という名前を渡すと、npm のパッケージとしての `pnpm` が `dependencies` に入ってしまう。

## スクリプトの中の `npm run`

`scripts` の中の `npm run format:check` は、npm が入っていれば動く。npm を使わない環境にするなら `pnpm format:check` に書き換える。npm の `npm_config_*` の環境変数を設定していた CI やシェルは、`pnpm_config_*` に書き換える（[「設定の置き場所」](../config/README.md)）。

## ワークスペースを移す

ルートの `package.json` に `workspaces` 欄のある npm のワークスペースでは、最初の `pnpm install` が `pnpm-workspace.yaml` を作る。

```console
$ pnpm install
[WARN] Created "pnpm-workspace.yaml" from the "workspaces" field in package.json.
Scope: all 3 workspace projects
Error: ERR_PNPM_FETCH_404

  × installing dependencies
  ╰─▶ Failed to resolve dependency tree: GET https://registry.npmjs.org/@acme%2Fa: Not Found - 404

      Failed to resolve @acme/a@*
  help: @acme/a is not in the npm registry, or you have no permission to fetch it.

        No authorization header was set for the request.
```

**npm のワークスペースでは `"@acme/a": "*"` のような依存が隣のパッケージにリンクされるが、pnpm は既定でレジストリを探しに行く。** ワークスペースのパッケージへの依存は、`"@acme/a": "workspace:*"` に書き換える（[「`workspace:`: ワークスペースのパッケージに依存する」](../workspace/protocol.md)）。書き換えを後回しにしたいなら、`pnpm-workspace.yaml` に `linkWorkspacePackages: true` と書けば、範囲を満たすワークスペースのパッケージがリンクされる。

## `npm` で入れられないようにする

チームの誰かがうっかり `npm install` を実行して、`package-lock.json` を作り直すのを防ぎたいなら、`preinstall` スクリプトに `only-allow` を書く。npm や Yarn でインストールしようとするとエラーで止まる。pnpm は、この行がちょうど `npx only-allow pnpm` のときは実行を飛ばすので、`pnpm install` は遅くならない。

```json
  "scripts": {
    "preinstall": "npx only-allow pnpm"
  }
```
