# `pnpm outdated`: 新しいバージョンが出た依存を探す

依存を更新する前に、どれに新しいバージョンが出ているかを知りたい。`pnpm outdated` は、直接の依存のうち、ロックファイルのバージョンより新しいバージョンがレジストリにあるものを表にする。

```console
$ pnpm outdated
┌─────────┬─────────┬────────┐
│ Package │ Current │ Latest │
├─────────┼─────────┼────────┤
│ chalk   │ 4.1.0   │ 6.0.1  │
└─────────┴─────────┴────────┘
```

`Current` は入っているバージョン、`Latest` は `latest` タグのバージョンである。`--long` を付けると、パッケージの URL の列が増える。

```console
$ pnpm outdated --long
┌─────────┬─────────┬────────┬───────────────────────────────────────┐
│ Package │ Current │ Latest │ Details                               │
├─────────┼─────────┼────────┼───────────────────────────────────────┤
│ chalk   │ 4.1.0   │ 6.0.1  │ https://github.com/chalk/chalk#readme │
└─────────┴─────────┴────────┴───────────────────────────────────────┘
```

## `--compatible`: 範囲の中の新しいバージョンだけを見る

`latest` はメジャーバージョンをまたぐことがある。`package.json` の範囲の中で上げられるものだけを知りたいなら、`--compatible` を付ける。`chalk` の範囲は `^4.1.0` なので、`Latest` の列には範囲の中の最新の 4.1.2 が出る。

```console
$ pnpm outdated --compatible
┌─────────┬─────────┬────────┐
│ Package │ Current │ Latest │
├─────────┼─────────┼────────┤
│ chalk   │ 4.1.0   │ 4.1.2  │
└─────────┴─────────┴────────┘
```

この表に出るものは、`pnpm update` で上がる。`--compatible` なしの表にだけ出るものは、`pnpm update --latest` で上げることになる（[「`pnpm update`: 依存を新しくする」](../deps/update.md)）。

## CI で使う

`pnpm outdated` は、古い依存が一つでもあれば終了コード 1 で終わる。結果をほかのツールで処理するなら、`--format json`（`--json`）で JSON にする。

```console
$ pnpm outdated --format json
{
  "chalk": {
    "current": "4.1.0",
    "latest": "6.0.1",
    "wanted": "4.1.0",
    "isDeprecated": false,
    "dependencyType": "dependencies"
  }
}
```

| オプション | 内容 |
|---|---|
| `--compatible` | `package.json` の範囲の中の新しいバージョンだけを出す |
| `--long` | URL の列を足す |
| `--format <形式>` | `table`（既定）、`list`、`json` |
| `--prod`、`-P` / `--dev`、`-D` | `dependencies` などだけ、`devDependencies` だけを調べる |
| `--global`、`-g` | グローバルに入れたパッケージを調べる |

## 公開直後のバージョンは出ない

`pnpm outdated` は、公開から `minimumReleaseAge` の日数がたっていないバージョンを候補にしない。本書の実行例の環境ではこの日数を 7 日にしている。`devDependencies` に `@types/node` 26.6.9 を入れたプロジェクトで調べると、`Latest` には 7 日以上前に出た 26.6.10 が出る。`--minimum-release-age 0` で日数の制限を外すと、6 日前に出た 26.6.11 も候補になる。

```console
$ pnpm outdated
┌───────────────────┬─────────┬─────────┐
│ Package           │ Current │ Latest  │
├───────────────────┼─────────┼─────────┤
│ @types/node (dev) │ 26.6.9  │ 26.6.10 │
├───────────────────┼─────────┼─────────┤
│ chalk             │ 4.1.0   │ 6.0.1   │
└───────────────────┴─────────┴─────────┘
$ pnpm outdated --minimum-release-age 0
┌───────────────────┬─────────┬─────────┐
│ Package           │ Current │ Latest  │
├───────────────────┼─────────┼─────────┤
│ @types/node (dev) │ 26.6.9  │ 26.6.11 │
├───────────────────┼─────────┼─────────┤
│ pnpm (dev)        │ 12.23.0 │ 12.25.1 │
├───────────────────┼─────────┼─────────┤
│ chalk             │ 4.1.0   │ 6.0.1   │
└───────────────────┴─────────┴─────────┘
```

二つ目の表には `pnpm` も出ている。`package.json` の `devEngines.packageManager` で固定した pnpm のバージョンも、`pnpm outdated` は依存の一つとして調べる（[「`devEngines.packageManager`: `pnpm` のバージョンを固定する」](../versions/package-manager.md)）。
