# `packageExtensions`: 依存の `package.json` を補う

`legacy-fmt` は、警告の文字列を黄色にして返す小さなパッケージで、中で `picocolors` を読んでいる。ところが、その `package.json` の `dependencies` には `picocolors` が書かれていない。npm の平らな `node_modules` では、たまたまほかの依存が `picocolors` を連れてきていれば動いてしまう書き忘れである。pnpm では動かない。

```console
$ node warn.mjs
node:internal/modules/package_json_reader:331
  throw new ERR_MODULE_NOT_FOUND(packageName, fileURLToPath(base), null);
        ^

Error [ERR_MODULE_NOT_FOUND]: Cannot find package 'picocolors' imported from /home/alice/work/hello/node_modules/.pnpm/legacy-fmt@file+..+legacy-fmt/node_modules/legacy-fmt/index.js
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

エラーの `imported from` を見ると、`picocolors` を読もうとしたのはプロジェクトのコードではなく、仮想ストアの中の `legacy-fmt` だと分かる。`picocolors` がプロジェクトのどこにもないので、依存の側の逃げ道（`.pnpm/node_modules`）でも見つからなかった。

プロジェクトの `package.json` に `picocolors` を足しても、`legacy-fmt` からは見えない。`legacy-fmt` の依存として足す必要がある。`packageExtensions` は、依存の `package.json` に欄を書き足したものとして、pnpm に依存を解決させる。

```console
$ cat pnpm-workspace.yaml
packageExtensions:
  legacy-fmt:
    dependencies:
      picocolors: ^1.1.1
$ pnpm install
✓ Lockfile passes supply-chain policies (verified 62ms ago)
Packages: +2
++
Progress: resolved 2, reused 10, downloaded 0, added 2, done
Done in 17ms using pnpm v12.23.0
$ node warn.mjs
warning: disk is almost full
$ pnpm why picocolors
picocolors@1.1.1
└─┬ legacy-fmt
  └── hello@1.0.0 (dependencies)

Found 1 version of picocolors
```

`pnpm why` を見ると、`picocolors` は `legacy-fmt` の依存として入っている。

## 書き方

キーには名前か、`名前@範囲` を書く。範囲を付けると、そのバージョンのものだけに足す。足せる欄は `dependencies`、`optionalDependencies`、`peerDependencies`、`peerDependenciesMeta` である。

```yaml
packageExtensions:
  legacy-fmt@1:
    dependencies:
      picocolors: ^1.1.1
  react-redux:
    peerDependencies:
      react-dom: "*"
```

足すことはできるが、消すことはできない。依存を取り除いたり、求めるバージョンを変えたりしたいなら、`overrides` を使う（[「`overrides`: 依存のバージョンを差し替える」](overrides.md)）。

書き忘れは `legacy-fmt` の側の不具合なので、直したら上流にも知らせたい。上流が直したバージョンに上げたら、`packageExtensions` の項目を消す。
