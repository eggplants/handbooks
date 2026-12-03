# `pnpm add`: 依存を足す

新しいプロジェクトを始めるときは、まず `package.json` を作る。`pnpm init` はカレントディレクトリに `package.json` を書く。

```console
$ mkdir hello && cd hello
$ pnpm init
Wrote to /home/alice/hello/package.json

{
  "name": "hello",
  "version": "1.0.0",
  "description": "",
  "main": "index.js",
  "scripts": {
    "test": "echo \"Error: no test specified\" && exit 1"
  },
  "keywords": [],
  "author": "",
  "license": "ISC",
  "devEngines": {
    "packageManager": {
      "name": "pnpm",
      "version": "12.23.0",
      "onFail": "download"
    }
  },
  "packageManager": "pnpm@12.23.0",
  "type": "module"
}
```

npm 11 の `npm init -y` が書くものと比べると、違いは二つある。一つは `devEngines.packageManager` と `packageManager` の欄で、pnpm はこのプロジェクトで使う pnpm のバージョンをここに書く。ほかのマシンで別のバージョンの pnpm が実行されたときには、書いたバージョンをダウンロードして切り替える。もう一つは `"type"` で、npm が `"commonjs"` と書くところに、pnpm は `"module"` と書く。`.js` のファイルは ES モジュールとして読まれる。

**`pnpm init` が書く pnpm のバージョンは、実行している pnpm のバージョンとは限らない。** pnpm は npm レジストリの `latest` タグを調べ、実行中のものより新しければそちらを書く。この固定の仕組みは[「`devEngines.packageManager`: `pnpm` のバージョンを固定する」](../versions/package-manager.md)で説明する。

## 依存を足す

`pnpm add` にパッケージの名前を渡すと、pnpm は最新のバージョンを選んで `dependencies` に書き、`node_modules` に入れる。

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

`Packages: +2` は、`node_modules` に入ったパッケージの数である。`debug` が `ms` に依存しているので二つになった。最後の `dependencies:` の段には、`package.json` に書いた直接の依存だけが並ぶ。

開発のときにしか使わないツールは、`-D`（`--save-dev`）を付けて `devDependencies` に入れる。

```console
$ pnpm add -D prettier
✓ Lockfile passes supply-chain policies (verified 4s ago)
Packages: +1
+
Progress: resolved 1, reused 1, downloaded 1, added 1, done

devDependencies:
+ prettier 3.10.1

Done in 295ms using pnpm v12.23.0
```

1 行目は、ロックファイルに記録した依存が、公開からの日数などの条件を満たしているかを確かめた結果である（[「依存から身を守る」](../security/README.md)）。

二つのパッケージを足したあとの `package.json` の末尾は次のようになる。

```json
  "dependencies": {
    "debug": "^4.4.3"
  },
  "devDependencies": {
    "prettier": "^3.10.1"
  }
```

バージョンには `^` が付く。`^4.4.3` は「4.4.3 以上で 5.0.0 未満」という範囲で、あとで `pnpm update` を実行すると、この範囲の中で新しいバージョンに上がる。

## 足すときによく使うオプション

| オプション | 書き込む先と書き方 |
|---|---|
| なし、`-P`、`--save-prod` | `dependencies` |
| `-D`、`--save-dev` | `devDependencies` |
| `-O`、`--save-optional` | `optionalDependencies` |
| `-E`、`--save-exact` | `^` を付けず、バージョンをそのまま書く |
| `-g`、`--global` | プロジェクトではなく、グローバルに入れる |

バージョンを指定して足す方法、Git のリポジトリやローカルのディレクトリを依存にする方法は、[「バージョンの指定と取得元」](../deps/specs.md)にまとめた。
