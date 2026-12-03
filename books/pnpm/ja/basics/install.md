# `pnpm install`: ロックファイルどおりに入れる

リポジトリをクローンした直後には `node_modules` がない。`pnpm install` は `package.json` と `pnpm-lock.yaml` を読み、ロックファイルに記録されたバージョンで `node_modules` を作る。

```console
$ pnpm install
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
```

2 行目の `Lockfile is up to date, resolution step is skipped` は、ロックファイルが `package.json` と食い違っていないので、どのバージョンを入れるかを決め直さずにロックファイルを使った、という意味である。レジストリに `debug` の新しいバージョンが出ていても、ロックファイルにある 4.4.3 が入る。同じロックファイルからは、どのマシンでも同じ `node_modules` ができる。

`node_modules` がすでにロックファイルどおりなら、何もしない。

```console
$ pnpm install
Already up to date
Done in 2ms using pnpm v12.23.0
```

`package.json` を手で書き換えたあとに `pnpm install` を実行すると、pnpm は足りない依存のバージョンを選んでロックファイルを更新する。`pnpm add` を使わずに依存を書き足した場合も、これで `node_modules` とロックファイルが追いつく。

## `--frozen-lockfile`: ロックファイルを書き換えない

CI では、ロックファイルが `package.json` と食い違っていたら、黙って更新するより失敗してほしい。`--frozen-lockfile` を付けると、pnpm はロックファイルを書き換えず、食い違いがあればエラーにする。次の例は `package.json` に `ms` を書き足したが、ロックファイルを更新しないままコミットした状態である。

```console
$ pnpm install --frozen-lockfile
Error: ERR_PNPM_OUTDATED_LOCKFILE

  × installing dependencies
  ╰─▶ Cannot install with "frozen-lockfile" because pnpm-lock.yaml is not up to date with package.json.

        Failure reason:
        specifiers in the lockfile don't match specifiers in package.json:
      * in importers["."]:
      * 1 dependency was added: ms@^2.1.3
  help: Regenerate the lockfile with `pnpm install --lockfile-only` so that pnpm-lock.yaml reflects the current package.json, then re-run `pnpm install --frozen-lockfile`.
```

**CI の上では `--frozen-lockfile` を付けなくても同じ動きになる。** pnpm は環境変数 `CI` などから CI を見分け、ロックファイルがあれば `--frozen-lockfile` を既定にする。

```console
$ CI=true pnpm install
Error: ERR_PNPM_OUTDATED_LOCKFILE

  × installing dependencies
  ╰─▶ Cannot install with "frozen-lockfile" because pnpm-lock.yaml is not up to date with package.json.

        Failure reason:
        specifiers in the lockfile don't match specifiers in package.json:
      * in importers["."]:
      * 1 dependency was added: ms@^2.1.3
  help: Regenerate the lockfile with `pnpm install --lockfile-only` so that pnpm-lock.yaml reflects the current package.json, then re-run `pnpm install --frozen-lockfile`.
```

CI でロックファイルの更新を許したいときは `--no-frozen-lockfile` を付ける。CI の判定そのものを止めるには `CI=false` にする。

`pnpm ci` は、`node_modules` を消してから `--frozen-lockfile` で入れ直す。npm の `npm ci` に当たる。

## `--prod`: `devDependencies` を入れない

本番のサーバーやコンテナのイメージに、テストや整形のツールは要らない。`--prod`（`-P`）を付けると、`devDependencies` を入れず、すでに入っていれば取り除く。

```console
$ pnpm install --prod
✓ Lockfile passes supply-chain policies (verified 2m ago)
Lockfile is up to date, resolution step is skipped
Packages: -1
-

devDependencies:
- prettier 3.10.1

Done in 11ms using pnpm v12.23.0
$ ls node_modules
debug
```

`--prod` を付けずにもう一度 `pnpm install` を実行すれば、`devDependencies` も戻る。

## よく使うオプション

| オプション | 内容 |
|---|---|
| `--frozen-lockfile` | ロックファイルを書き換えない。食い違いがあればエラー |
| `--no-frozen-lockfile` | CI の上でもロックファイルの更新を許す |
| `--prod`、`-P` | `devDependencies` を入れない |
| `--offline` | ストアにあるパッケージだけを使い、ネットワークに出ない |
| `--prefer-offline` | キャッシュしたメタデータが古くても使い、足りないものだけを取りに行く |
| `--lockfile-only` | `node_modules` に触れず、ロックファイルだけを更新する |
| `--dry-run` | 何が変わるかを表示するだけで、何も書かない |
