# 宣言していない依存は読めない

`debug` を入れたプロジェクトでは、`debug` が使う `ms` もディスクにある。npm で入れた `node_modules` なら、`ms` も直下に置かれるので、`package.json` に書かなくても `import ms from "ms"` が動く。pnpm では動かない。

```console
$ cat src/days.js
import ms from "ms";

console.log(ms("2 days"));
$ node src/days.js
node:internal/modules/package_json_reader:331
  throw new ERR_MODULE_NOT_FOUND(packageName, fileURLToPath(base), null);
        ^

Error [ERR_MODULE_NOT_FOUND]: Cannot find package 'ms' imported from /home/alice/work/hello/src/days.js
    at Object.getPackageJSONURL (node:internal/modules/package_json_reader:331:9)
    at packageResolve (node:internal/modules/esm/resolve:784:25)
    at moduleResolve (node:internal/modules/esm/resolve:873:18)
    at defaultResolve (node:internal/modules/esm/resolve:1006:11)
    at #cachedDefaultResolve (node:internal/modules/esm/loader:705:20)
    at #resolveAndMaybeBlockOnLoaderThread (node:internal/modules/esm/loader:725:38)
    at ModuleLoader.resolveSync (node:internal/modules/esm/loader:763:56)
    at #resolve (node:internal/modules/esm/loader:687:17)
    at ModuleLoader.getOrCreateModuleJob (node:internal/modules/esm/loader:607:35)
    at ModuleJob.syncLink (node:internal/modules/esm/module_job:276:33) {
  code: 'ERR_MODULE_NOT_FOUND'
}

Node.js v24.22.2
```

Node.js は `src/days.js` の置き場所から親へ `node_modules/ms` を探すが、プロジェクトの `node_modules` の直下には `debug` と `prettier` しかない。

```console
$ ls node_modules
debug
prettier
```

`package.json` に書かずに読めてしまう依存は、幽霊依存（phantom dependency）と呼ばれる。npm ではたまたま動くが、`debug` が `ms` を使うのをやめた日や、`ms` のメジャーバージョンを上げた日に、何も触っていないプロジェクトが壊れる。pnpm では最初から動かないので、書き忘れにすぐ気づく。直し方は使う依存を `package.json` に書くことである。

```console
$ pnpm add ms
✓ Lockfile passes supply-chain policies (verified 2m ago)
Lockfile is up to date, resolution step is skipped
Already up to date

dependencies:
+ ms 2.1.3

Done in 66ms using pnpm v12.23.0
$ node src/days.js
172800000
```

## 依存の側からは読める

厳しいのはプロジェクトのコードに対してだけである。仮想ストアの中には、すべてのパッケージへのリンクを並べた `node_modules/.pnpm/node_modules` がある。

```console
$ ls node_modules/.pnpm/node_modules
ms
```

![プロジェクトのコードからは宣言した依存だけが見え、依存のコードからは .pnpm/node_modules に並ぶすべてのパッケージが見える](../images/strict.svg)

依存のコードが `node_modules` を親へたどると、自分の依存のリンクの次に、この `.pnpm/node_modules` に行き着く。自分の `package.json` に書き忘れたパッケージがあっても、ここで見つかる。公開されているパッケージの中には、宣言していないパッケージを読むものがあるので、pnpm は既定でこの逃げ道を残している。プロジェクトのコードは `.pnpm` の外にあるので、この場所にはたどり着かない。

どのパッケージをここに並べるかは `hoistPattern` で決まり、既定は `*`（すべて）である。

## 直下に出す: `publicHoistPattern`

ツールによっては、自分のプラグインをプロジェクトの `node_modules` の直下から探すものがある。プロジェクトが宣言していないパッケージを直下に出したいときは、`pnpm-workspace.yaml` の `publicHoistPattern` に名前のパターンを書く。

```console
$ cat pnpm-workspace.yaml
publicHoistPattern:
  - ms
$ pnpm install
[WARN] The modules directory at "/home/alice/work/hello/node_modules" has to be recreated. This modules directory was created using a different public-hoist-pattern value.
✓ Lockfile passes supply-chain policies (verified 4m ago)
Lockfile is up to date, resolution step is skipped
Packages: +3
+++
Progress: resolved 3, reused 3, downloaded 0, added 3, done

dependencies:
+ debug 4.4.3

devDependencies:
+ prettier 3.10.1

Done in 13ms using pnpm v12.23.0
$ ls -l node_modules | tail -n +2
lrwxrwxrwx 1 alice alice 36 Dec  3 00:35 debug -> .pnpm/debug@4.4.3/node_modules/debug
lrwxrwxrwx 1 alice alice 30 Dec  3 00:35 ms -> .pnpm/ms@2.1.3/node_modules/ms
lrwxrwxrwx 1 alice alice 43 Dec  3 00:35 prettier -> .pnpm/prettier@3.10.1/node_modules/prettier
```

`node_modules` の形を変える設定を変えると、pnpm は `node_modules` を作り直す。1 行目の警告はそのことを知らせている。

パターンには `*` が使え、`!` を付けると除外になる（`"*eslint*"`、`"!@types/react"`）。`shamefullyHoist: true` は `publicHoistPattern` を `*` にするのと同じで、すべてのパッケージを直下に出す。直下に出したパッケージはプロジェクトのコードからも読めるので、出す範囲は必要なものに絞る。

| 設定 | 既定 | 出す場所 |
|---|---|---|
| `hoistPattern` | `["*"]` | `node_modules/.pnpm/node_modules`（依存からだけ見える） |
| `publicHoistPattern` | `[]` | `node_modules`（プロジェクトからも見える） |
| `shamefullyHoist` | `false` | `true` なら、すべてを `node_modules` に出す |
