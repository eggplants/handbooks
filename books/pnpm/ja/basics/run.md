# `pnpm run`: スクリプトを実行する

`package.json` の `scripts` に書いたコマンドは、`pnpm run <名前>` で実行する。例のプロジェクトには `src/index.js` を動かす `start`、`prettier` で整形する `format`、テストの `test` を書いた。

```json
  "scripts": {
    "test": "node --test",
    "start": "node src/index.js",
    "format": "prettier --write src"
  },
```

名前を付けずに `pnpm run` を実行すると、スクリプトの一覧が出る。`test` や `start` のように npm が特別に扱う名前は、`Lifecycle scripts` の段に分けて表示される。

```console
$ pnpm run
Lifecycle scripts:
  test
    node --test
  start
    node src/index.js

Commands available via "pnpm run":
  format
    prettier --write src
```

`run` は省いてよい。`pnpm format` は `pnpm run format` と同じである。

```console
$ pnpm start
$ node src/index.js
hello from v24.22.2
$ pnpm format
$ prettier --write src
src/index.js 21ms
```

出力の 1 行目は pnpm が表示したもので、これから実行するコマンドを示している。`prettier` はグローバルには入っていないが、スクリプトの中では動く。pnpm がスクリプトを実行するときに、`node_modules/.bin` を PATH の先頭に足すためである。

**`pnpm install` や `pnpm update` のように、pnpm のコマンドと同じ名前のスクリプトは、`run` を省くと呼べない。** `pnpm update` は pnpm の `update` コマンドを実行するので、`update` という名前のスクリプトは `pnpm run update` で呼ぶ。

## スクリプトに引数を渡す

スクリプト名のあとに書いた引数は、スクリプトのコマンドの末尾にそのまま付く。

```console
$ pnpm format --check
$ prettier --write src --check
Checking formatting...
All matched files use Prettier code style!
```

**npm と違い、pnpm は `--` を取り除かない。** npm では `npm run format -- --check` と書くところだが、pnpm で同じように書くと、`--` もスクリプトに渡る。`prettier` は `--` のあとの `--check` をファイル名として扱い、失敗する。

```console
$ pnpm run format -- --check
$ prettier --write src -- --check
src/index.js 23ms (unchanged)
[error] No files matching the pattern were found: "--check".
[ELIFECYCLE] Command failed with exit code 2.
```

スクリプト名のあとはすべてスクリプトのものなので、pnpm 自身のオプションはスクリプト名より前に置く（`pnpm --silent run format`）。

## スクリプトの前に `node_modules` を確かめる

`pnpm run` は、スクリプトを実行する前に `node_modules` が `package.json` とロックファイルに合っているかを確かめ、古ければ先に `pnpm install` をする。クローンしたばかりのリポジトリで `pnpm start` を実行すると、インストールが済んでからスクリプトが動く。

```console
$ pnpm start
✓ Lockfile passes supply-chain policies (verified 2m ago)
Lockfile is up to date, resolution step is skipped
Packages are hard linked from the content-addressable store to the virtual store.
  Content-addressable store is at: /home/alice/.local/share/pnpm/store/v11
  Virtual store is at:             node_modules/.pnpm
Packages: +3
+++
Progress: resolved 3, reused 3, downloaded 0, added 3, done

dependencies:
+ debug 4.4.3

devDependencies:
+ prettier 3.10.1

Done in 12ms using pnpm v12.23.0
$ node src/index.js
hello from v24.22.2
```

この動きは `verifyDepsBeforeRun` という設定で変えられる。既定は `install` で、`warn` にすると警告だけを出し、`error` にすると失敗し、`false` にすると確かめない。

## スクリプトのないコマンドを実行する

`pnpm <名前>` の名前がスクリプトにも pnpm のコマンドにもなければ、pnpm はそれを `node_modules/.bin` のコマンドとして実行する。

```console
$ pnpm prettier --version
3.10.1
```

この使い方の詳しいことは[「`pnpm exec`: 依存のコマンドを実行する」](../run/exec.md)で、`pre` や `post` の付いたスクリプトの扱いは[「ライフサイクルスクリプト」](../run/lifecycle.md)で説明する。
