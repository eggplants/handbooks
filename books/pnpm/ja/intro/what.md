# `pnpm` とはなにか

pnpm は Node.js のパッケージを管理するコマンドラインツールである。npm や Yarn と同じく、`package.json` に書いた依存をレジストリから取ってきて `node_modules` に並べ、`scripts` に書いたコマンドを実行する。名前は performant npm の略である。2016 年に始まったプロジェクトで、現在は Zoltan Kochan 氏を中心に開発されている（<https://github.com/pnpm/pnpm>）。ライセンスは MIT である。

pnpm 11 までは Node.js で動く JavaScript のプログラムだったが、pnpm 12 は Rust で書き直された。配布されているのは OS と CPU ごとの単一の実行ファイルで、pnpm 自身は Node.js なしで動く。

## パッケージをマシンに一つだけ置く

プロジェクトで `pnpm add` を実行すると、pnpm はパッケージをダウンロードしてストアに置き、そこから `node_modules` へリンクを張る。ストアはマシンに一つのディレクトリで、`Content-addressable store is at:` の行からその場所が分かる。

```console
$ pnpm add debug
Progress: resolved 0, reused 0, downloaded 1, added 0
Packages are hard linked from the content-addressable store to the virtual store.
  Content-addressable store is at: /home/alice/.local/share/pnpm/store/v11
  Virtual store is at:             node_modules/.pnpm
Packages: +2
++
Progress: resolved 2, reused 0, downloaded 2, added 2, done

dependencies:
+ debug 4.4.3

Done in 151ms using pnpm v12.23.0
```

`debug` は `ms` に依存しているので、入ったパッケージは二つになる。別のプロジェクトで同じバージョンの `debug` を足すと、今度はダウンロードが起きない。最後の `Progress` の行の `reused 2, downloaded 0` は二つのパッケージをストアから使い回したことを示している。

```console
$ pnpm add debug
Progress: resolved 0, reused 1, downloaded 0, added 0
Packages are hard linked from the content-addressable store to the virtual store.
  Content-addressable store is at: /home/alice/.local/share/pnpm/store/v11
  Virtual store is at:             node_modules/.pnpm
Packages: +2
++
Progress: resolved 2, reused 2, downloaded 0, added 2, done

dependencies:
+ debug 4.4.3

Done in 10ms using pnpm v12.23.0
```

ストアのファイルと `node_modules` のファイルはハードリンクなので、二つ目のプロジェクトはディスクをほとんど使わない。仕組みは[「ストアとハードリンク」](../node-modules/store.md)で説明する。

## 既定で許さないこと

pnpm は npm なら黙って通すことのいくつかを、既定で止める。

- `package.json` に書いていないパッケージは、プロジェクトのコードから読めない（[「宣言していない依存は読めない」](../node-modules/strict.md)）。
- 依存のビルドスクリプト（`postinstall` など）は、許可したパッケージのものしか実行しない（[「`allowBuilds`: 依存のビルドスクリプトを許可する」](../security/builds.md)）。
- 公開から 1 日（1440 分）たっていないバージョンは、インストールの候補にしない（[「`minimumReleaseAge`: 公開直後のバージョンを避ける」](../security/release-age.md)）。

二つ目には、npm から移ってすぐに出会うことがある。ビルドスクリプトを持つ `esbuild` を足すと、`package.json` とロックファイルは書き換わるが、コマンドはエラーで終わる。

```console
$ pnpm add -D esbuild
✓ Lockfile passes supply-chain policies (verified 8s ago)
Packages: +2
++
Progress: resolved 2, reused 1, downloaded 2, added 2, done

devDependencies:
+ esbuild 0.28.2

Error: ERR_PNPM_IGNORED_BUILDS

  × adding a new package
  ╰─▶ Ignored build scripts: esbuild@0.28.2
  help: Run "pnpm approve-builds" to pick which dependencies should be allowed to run scripts.
```

`pnpm approve-builds esbuild` で許可すると、pnpm は許可を `pnpm-workspace.yaml` に書き、`esbuild` のビルドスクリプトを実行する。

## `npm` のコマンドとの対応

日々使うコマンドは npm とほぼ同じ形をしている。違うのは、パッケージを足すコマンドが `install` ではなく `add` であることと、スクリプトを `run` なしで呼べることである。

| npm | pnpm |
|---|---|
| `npm install` | `pnpm install` |
| `npm install <pkg>` | `pnpm add <pkg>` |
| `npm install -D <pkg>` | `pnpm add -D <pkg>` |
| `npm uninstall <pkg>` | `pnpm remove <pkg>` |
| `npm update` | `pnpm update` |
| `npm run <script>` | `pnpm <script>` または `pnpm run <script>` |
| `npm exec <cmd>`、`npx <cmd>` | `pnpm exec <cmd>`、`pnx <cmd>` |
| `npm ci` | `pnpm ci` または `pnpm install --frozen-lockfile` |

`pnpm` には `pn` という短い別名もあり、`pn add debug` のように使える。

npm と違い、pnpm はオプションを一つずつ検査する。そのコマンドにないオプションを渡すと、無視せずにエラーにし、綴りの近いオプションがあれば教えてくれる。

```console
$ pnpm add debug --save-exactly
error: unexpected argument '--save-exactly' found

  tip: a similar argument exists: '--save-exact'

Usage: pnpm add --save-exact <PACKAGE_NAMES>...

For more information, try '--help'.
```
