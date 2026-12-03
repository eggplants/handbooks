# `devEngines.runtime`: Node.js のバージョンを固定する

手元の Node.js は 24 だが、このプロジェクトは本番と同じ Node.js 22 で動かしたい。`pnpm runtime set` は、Node.js のバージョンをプロジェクトに固定し、そのバージョンをダウンロードする。

```console
$ pnpm runtime set node 22
✓ Lockfile passes supply-chain policies (verified 23s ago)
Downloading node@runtime:22.23.5: 0.00 B/56.85 MB
Downloading node@runtime:22.23.5: 56.85 MB/56.85 MB, done
Packages: +1
+
Progress: resolved 1, reused 3, downloaded 1, added 1, done

devDependencies:
+ node 22.23.5

To make the bare "node" command project-aware, run "pnpm shim add node".
Done in 2.2s using pnpm v12.23.0
$ git diff -U0 package.json
diff --git a/package.json b/package.json
index 1269602..2f3bcb6 100644
--- a/package.json
+++ b/package.json
@@ -18,0 +19,5 @@
+    },
+    "runtime": {
+      "name": "node",
+      "version": "22.23.5",
+      "onFail": "download"
```

`22` を渡すと 22 系の最新が選ばれ、`devEngines.runtime` にそのバージョンが書かれる。ダウンロードした Node.js のバージョンとハッシュはロックファイルにも記録される。範囲で固定したいなら、`package.json` の `version` を `"^22.0.0"` のように書き換えてから `pnpm install` する。

## どこで固定が効くか

固定した Node.js は、pnpm を通して動かすものに使われる。シェルで `node` を直接打つと、これまでどおり PATH にある Node.js が動く。

```console
$ node --version
v24.22.2
$ pnpm exec node --version
v22.23.5
$ pnpm start
$ node src/index.js
hello from v22.23.5
```

スクリプト、`pnpm exec`、依存のビルドスクリプトは固定した Node.js で動く。チームの全員と CI で同じ Node.js を使わせるには、これで足りる。

## シェルの `node` もプロジェクトに合わせる

シェルで打つ `node` も、プロジェクトに合わせて切り替えたいことがある。pnpm で Node.js をグローバルに入れると、`PNPM_HOME/bin` に置かれる `node` は、プロジェクトの固定を見て動くバージョンを選ぶ。

```console
$ pnpm runtime set node 24.22.3 -g
.../global/v11/21a55-18ed7a822bd0b252-0  | Progress: resolved 1, reused 0, downloaded 0, added 0
Downloading node@runtime:24.22.3: 0.00 B/58.33 MB
Downloading node@runtime:24.22.3: 58.33 MB/58.33 MB, done
Packages are hard linked from the content-addressable store to the virtual store.
  Content-addressable store is at: /home/alice/.local/share/pnpm/store/v11
  Virtual store is at:             .local/share/pnpm/store/v11/links
.../global/v11/21a55-18ed7a822bd0b252-0  | Progress: resolved 1, reused 0, downloaded 1, added 1, done

dependencies:
+ node 24.22.3

Done in 2.1s using pnpm v12.23.0
$ which node
/home/alice/.local/share/pnpm/bin/node
$ node --version
v24.22.3
```

この `node` を、Node.js 22 を固定したプロジェクトの中で実行すると、22 が動く。環境変数 `PNPM_SHIM_BYPASS=1` を付けると、プロジェクトの固定を無視して、グローバルに入れた 24 が動く。

```console
$ cd ~/work/hello
$ node --version
v22.23.5
$ PNPM_SHIM_BYPASS=1 node --version
v24.22.3
```

シェルの設定ファイルにフックを書く必要はない。`PNPM_HOME/bin` の `node` が実行されるたびにカレントディレクトリから上へプロジェクトを探し、固定を読む。固定として読むのは `devEngines.runtime` と `engines.runtime` で、`node` については `.node-version` と `.nvmrc` も読む。この切り替えをやめるには、グローバルの設定で `globalShims: false` にする。

**`pnpm runtime set node` で入れた Node.js には、`npm`、`npx`、`corepack` が付いてこない。** npm が要るなら、`pnpm add -g npm` で別に入れる。

| コマンド | 内容 |
|---|---|
| `pnpm runtime set node <バージョン>` | プロジェクトの `devEngines.runtime` に固定する |
| `pnpm runtime set node <バージョン> -g` | グローバルに入れる |
| `pnpm runtime set node lts -g` | LTS の最新をグローバルに入れる |

`<バージョン>` には `22`、`22.23.5`、`lts`、`latest` のほか、LTS のコード名（`jod` など）も渡せる。Deno（`deno`）と Bun（`bun`）も同じように扱える。
