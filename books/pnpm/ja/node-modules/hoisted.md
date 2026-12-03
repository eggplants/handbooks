# `nodeLinker`: `npm` と同じ平らな形にする

シンボリックリンクをうまく扱えないツールや環境がある。シンボリックリンクを置けないサーバーレスの環境や、Node.js を `--preserve-symlinks` で動かす場合などである。そうしたときは、`node_modules` を npm と同じ平らな形にできる。`pnpm-workspace.yaml` に `nodeLinker: hoisted` と書く。

```console
$ cat pnpm-workspace.yaml
nodeLinker: hoisted
$ pnpm install
[WARN] The modules directory at "/home/alice/work/hello/node_modules" has to be recreated. This modules directory was created using a different node-linker value.
✓ Lockfile passes supply-chain policies (verified 4m ago)
Lockfile is up to date, resolution step is skipped
Packages: +3
+++
Progress: resolved 3, reused 3, downloaded 0, added 3, done
Done in 14ms using pnpm v12.23.0
$ ls -l node_modules | head -4
total 0
drwxrwxr-x 3 alice alice 120 Dec  3 00:35 debug
drwxrwxr-x 2 alice alice 120 Dec  3 00:35 ms
drwxrwxr-x 5 alice alice 360 Dec  3 00:35 prettier
```

直下の三つは、シンボリックリンクではなく実際のディレクトリになった。`debug` の依存の `ms` も直下に並ぶので、[「宣言していない依存は読めない」](strict.md)で失敗した `src/days.js` は、`ms` を `package.json` に書かなくても動いてしまう。

```console
$ node src/days.js
172800000
```

ディレクトリの中のファイルはこれまでどおりストアからのハードリンクである。平らになるのは置き方だけで、ストアを共有してディスクを節約する仕組みは変わらない。

## `nodeLinker` の値

| 値 | `node_modules` の形 |
|---|---|
| `isolated` | 仮想ストアとシンボリックリンクを使う、pnpm の形（既定） |
| `hoisted` | npm や Yarn Classic と同じ平らな形 |
| `pnp` | `node_modules` を作らず、Yarn の Plug'n'Play の `.pnp.cjs` を書く |
| `loaded` | 実験的な形。ストアから直接パッケージを読み込む |

`hoisted` にすると、幽霊依存を見つけられるという pnpm の利点を手放すことになる。リンクを扱えないのが一部のパッケージだけなら、`nodeLinker` は `isolated` のままにして、そのパッケージだけを `publicHoistPattern` で直下に出すほうがよい。
