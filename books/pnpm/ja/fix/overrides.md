# `overrides`: 依存のバージョンを差し替える

`overrides` は、依存の木のどこかで求められたパッケージのバージョンを、依存が `package.json` に何と書いていても、指定したものに差し替える。`pnpm-workspace.yaml` に書く。

```console
$ cat pnpm-workspace.yaml
overrides:
  ms: 2.1.2
$ pnpm install
✓ Lockfile passes supply-chain policies (verified 39s ago)
Packages: +2 -1
++-
Progress: resolved 2, reused 3, downloaded 1, added 2, done
Done in 78ms using pnpm v12.23.0
$ pnpm why ms
ms@2.1.2
└─┬ debug@4.4.3
  └── hello@1.0.0 (dependencies)

Found 1 version of ms
```

`debug` は `ms` を `^2.1.3` で求めているが、`overrides` が勝つので、範囲の外の 2.1.2 が入った。`overrides` は、依存が求めた範囲を確かめずに差し替える。差し替えたバージョンで依存が動くかは、自分で確かめる。

使った `overrides` はロックファイルにも記録される。

```console
$ grep -A3 "^overrides" pnpm-lock.yaml
overrides:
  ms: 2.1.2

importers:
```

## 書き方

キーで、どこの何を差し替えるかを選ぶ。

```yaml
overrides:
  # すべての foo を ^1.0.0 にする
  foo: ^1.0.0
  # 2.1.0 以上 3 未満を求められた bar だけを 3.0.0 にする
  "bar@^2.1.0": 3.0.0
  # qar の 1 系が使う zoo だけを 2 にする
  "qar@1>zoo": "2"
  # quux を別のパッケージに置き換える
  quux: "npm:@acme/quux@^1.0.0"
  # foo 1.0.0 が使う bar を取り除く
  "foo@1.0.0>bar": "-"
```

| キーの形 | 対象 |
|---|---|
| `<名前>` | 木のどこにあっても、その名前のパッケージ |
| `<名前>@<範囲>` | その範囲で求められたものだけ |
| `<親>><名前>` | 親のパッケージが直接求めたものだけ |

値に `-` を書くと、その依存を取り除く。使わない機能のための大きな依存を外したいときに使う。

**`overrides` は依存の側を確かめずに効くので、範囲を広く取りすぎない。** 脆弱性の対策なら、`pnpm audit --fix` が書く `"minimist@<0.2.4": ^0.2.4` のように、問題のあるバージョンだけを選ぶ形にする（[「`pnpm audit`: 脆弱性のある依存を探す」](../inspect/audit.md)）。

## 依存の依存が Git を使うとき

[「バージョンの指定と取得元」](../deps/specs.md)で、依存の依存が Git の URL を使っていてインストールが止まる例を見た。`exotic` が `"debug": "github:debug-js/debug#4.4.3"` に依存している場合である。`exotic` の `debug` だけをレジストリのバージョンに差し替えれば、インストールできる。

```console
$ cat pnpm-workspace.yaml
overrides:
  "exotic>debug": "^4.4.3"
$ pnpm add file:../exotic
✓ Lockfile passes supply-chain policies (verified 39s ago)
Packages: +1
+
Progress: resolved 1, reused 9, downloaded 0, added 1, done

dependencies:
+ exotic file:../exotic(supports-color@7.2.0)

Done in 17ms using pnpm v12.23.0
$ pnpm why debug
debug@4.4.3
├─┬ exotic
│ └── hello@1.0.0 (dependencies)
└── hello@1.0.0 (dependencies)

Found 1 version of debug
```

## カタログと組み合わせる

ワークスペースでカタログを使っているなら、`overrides` の値に `catalog:` を書ける。依存の依存のバージョンを、プロジェクトの依存と同じカタログの範囲にそろえられる。

```yaml
catalog:
  debug: ^4.4.3
overrides:
  debug: "catalog:"
```
