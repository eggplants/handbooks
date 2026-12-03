# `pnpm audit`: 脆弱性のある依存を探す

コマンドライン引数を解析する `optimist` 0.6.1 を入れたプロジェクトで、`pnpm audit` を実行する。`pnpm audit` は、入っているパッケージのバージョンをレジストリに送り、報告されている脆弱性の勧告と照らし合わせる。

```console
$ pnpm audit
┌─────────────────────┬───────────────────────────────────────────────────┐
│ critical            │ Prototype Pollution in minimist                   │
├─────────────────────┼───────────────────────────────────────────────────┤
│ Package             │ minimist                                          │
├─────────────────────┼───────────────────────────────────────────────────┤
│ Vulnerable versions │ <0.2.4                                            │
├─────────────────────┼───────────────────────────────────────────────────┤
│ Patched versions    │ >=0.2.4                                           │
├─────────────────────┼───────────────────────────────────────────────────┤
│ Paths               │ .>optimist>minimist                               │
├─────────────────────┼───────────────────────────────────────────────────┤
│ More info           │ https://github.com/advisories/GHSA-xvch-5gv4-984h │
└─────────────────────┴───────────────────────────────────────────────────┘
┌─────────────────────┬───────────────────────────────────────────────────┐
│ moderate            │ Prototype Pollution in minimist                   │
├─────────────────────┼───────────────────────────────────────────────────┤
│ Package             │ minimist                                          │
├─────────────────────┼───────────────────────────────────────────────────┤
│ Vulnerable versions │ <0.2.1                                            │
├─────────────────────┼───────────────────────────────────────────────────┤
│ Patched versions    │ >=0.2.1                                           │
├─────────────────────┼───────────────────────────────────────────────────┤
│ Paths               │ .>optimist>minimist                               │
├─────────────────────┼───────────────────────────────────────────────────┤
│ More info           │ https://github.com/advisories/GHSA-vh95-rmgr-6w4m │
└─────────────────────┴───────────────────────────────────────────────────┘
2 vulnerabilities found
Severity: 1 moderate | 1 critical
```

脆弱性があるのは `optimist` そのものではなく、その依存の `minimist` である。`Paths` の `.>optimist>minimist` はプロジェクト（`.`）から `optimist` を経て `minimist` に至ることを示している。`pnpm why` で見ても同じである。

```console
$ pnpm why minimist
minimist@0.0.10
└─┬ optimist@0.6.1
  └── hello@1.0.0 (dependencies)

Found 1 version of minimist
```

## 依存の依存を直す: `--fix`

直接の依存なら、`pnpm update` で直ったバージョンに上げればよい。依存の依存は、間の依存（ここでは `optimist`）が範囲を広げてくれないと上がらない。`optimist` 0.6.1 は `minimist` を `~0.0.1` で求めているので、`pnpm update` では 0.0.10 から動かない。

`pnpm audit --fix` は、脆弱なバージョンを直ったバージョンに差し替える `overrides` を `pnpm-workspace.yaml` に書く。

```console
$ pnpm audit --fix
1 overrides were added to pnpm-workspace.yaml to fix vulnerabilities.
Run "pnpm install" to apply the fixes.

The added overrides:
{
  "minimist@<0.2.4": "^0.2.4"
}
$ cat pnpm-workspace.yaml
overrides:
  minimist@<0.2.4: ^0.2.4
```

`minimist@<0.2.4: ^0.2.4` は、「0.2.4 より前の `minimist` を求められたら、`^0.2.4` を入れる」という意味である。`pnpm install` で反映すると、勧告は消える。

```console
$ pnpm install
✓ Lockfile passes supply-chain policies (verified 475ms ago)
Packages: +2 -1
++-
Progress: resolved 2, reused 11, downloaded 1, added 2, done
Done in 79ms using pnpm v12.23.0
$ pnpm audit
No known vulnerabilities found
$ pnpm why minimist
minimist@0.2.4
└─┬ optimist@0.6.1
  └── hello@1.0.0 (dependencies)

Found 1 version of minimist
```

**`overrides` は、依存が求めた範囲を無視してバージョンを差し替える。** `optimist` が `minimist` 0.2.4 で動くかどうかは、pnpm は確かめない。テストを走らせて確かめてからコミットする。`overrides` の書き方は[「`overrides`: 依存のバージョンを差し替える」](../fix/overrides.md)で説明する。

`--fix=update` とすると、`overrides` を書かずに、ロックファイルの中で脆弱なパッケージを範囲の中の直ったバージョンに上げる。間の依存の範囲の中に直ったバージョンがあるなら、こちらで足りる。

## 勧告を絞る・無視する

`pnpm audit` は、勧告が一つでもあると終了コード 1 で終わる。CI で `high` 以上だけを問題にしたいなら、`--audit-level high` を付けるか、`pnpm-workspace.yaml` に書く。

```yaml
audit:
  level: high
  ignore:
    - GHSA-vh95-rmgr-6w4m
```

`ignore` にはプロジェクトに関係しないと判断した勧告の ID（`More info` の URL の末尾の `GHSA-` で始まる部分）を並べる。`pnpm audit --ignore <ID>` を実行すると、この一覧に書き足される。

| オプション | 内容 |
|---|---|
| `--audit-level <重大度>` | この重大度（`low`、`moderate`、`high`、`critical`）以上だけを出す |
| `--fix` | 直ったバージョンに差し替える `overrides` を書く |
| `--fix=update` | ロックファイルの中で直ったバージョンに上げる |
| `--prod`、`-P` / `--dev`、`-D` | `dependencies` などだけ、`devDependencies` だけを調べる |
| `--json` | JSON で出す |
| `--ignore <ID>` | 勧告を無視する一覧に書き足す |
