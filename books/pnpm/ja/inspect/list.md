# `pnpm list` / `pnpm why`: 入っている依存とその理由

`pnpm list`（別名 `ls`）はプロジェクトの直接の依存を表示する。

```console
$ pnpm list
Legend: production dependency, optional only, dev only

hello@1.0.0 /home/alice/hello
│
│   dependencies:
├── chalk@4.1.0
├── debug@4.4.3
│
│   devDependencies:
└── prettier@3.10.1

3 packages
```

`--depth` で、何段下まで表示するかを決める。`--depth 1` なら、直接の依存の依存まで出る。

```console
$ pnpm list --depth 1
Legend: production dependency, optional only, dev only

hello@1.0.0 /home/alice/hello
│
│   dependencies:
├─┬ chalk@4.1.0
│ ├── ansi-styles@4.3.0
│ └── supports-color@7.2.0
├─┬ debug@4.4.3
│ ├── ms@2.1.3
│ └── supports-color@7.2.0 peer
│
│   devDependencies:
└── prettier@3.10.1

7 packages
```

`debug` の下の `supports-color` に付いた `peer` は、`debug` がそれを peer 依存として求めていて、`chalk` が連れてきたものがそこに使われたことを示す。すべての段を出すには `--depth Infinity` とする。

| オプション | 内容 |
|---|---|
| `--depth <数>` | 何段下まで表示するか。既定は `0`（直接の依存だけ） |
| `--prod`、`-P` | `dependencies` と `optionalDependencies` だけ |
| `--dev`、`-D` | `devDependencies` だけ |
| `--long` | 説明、リポジトリ、置き場所も出す（`pnpm ll` も同じ） |
| `--json` | JSON で出す |
| `--parseable` | パッケージのディレクトリを 1 行に一つずつ出す |
| `--global`、`-g` | グローバルに入れたパッケージを出す |

`--parseable` は、ほかのコマンドに渡すのに向いている。各パッケージが仮想ストアのどこにあるかが分かる。

```console
$ pnpm list --parseable
/home/alice/hello
/home/alice/hello/node_modules/.pnpm/chalk@4.1.0/node_modules/chalk
/home/alice/hello/node_modules/.pnpm/debug@4.4.3_supports-color@7.2.0/node_modules/debug
/home/alice/hello/node_modules/.pnpm/prettier@3.10.1/node_modules/prettier
```

`debug` のディレクトリ名に `_supports-color@7.2.0` が付いているのは、peer 依存の解決結果ごとに別のディレクトリを作るためである。

## `pnpm why`: なぜ入っているか

`package.json` に書いた覚えのないパッケージが `node_modules` にあったら、`pnpm why` に名前を渡す。そのパッケージから、依存をたどってプロジェクトまで上った道筋が出る。

```console
$ pnpm why has-flag
has-flag@4.0.0
└─┬ supports-color@7.2.0
  ├─┬ chalk@4.1.0
  │ └── hello@1.0.0 (dependencies)
  └─┬ debug@4.4.3
    └── hello@1.0.0 (dependencies)

Found 1 version of has-flag
```

`has-flag` は `supports-color` の依存で、`supports-color` は `chalk` と `debug` の両方から使われている。この木から、`chalk` を外しても `has-flag` は消えないと見当が付く。実際に `pnpm remove chalk` のあとで調べ直すと、`debug` からの道筋だけが残っている。

```console
$ pnpm why has-flag
has-flag@4.0.0
└─┬ supports-color@7.2.0
  └─┬ debug@4.4.3
    └── hello@1.0.0 (dependencies)

Found 1 version of has-flag
```

名前には `*` を使ったパターンも書ける。

```console
$ pnpm why "color-*"
color-convert@2.0.1
└─┬ ansi-styles@4.3.0
  └─┬ chalk@4.1.0
    └── hello@1.0.0 (dependencies)

color-name@1.1.4
└─┬ color-convert@2.0.1
  └─┬ ansi-styles@4.3.0
    └─┬ chalk@4.1.0
      └── hello@1.0.0 (dependencies)

Found 1 version of color-convert
Found 1 version of color-name
```

同じパッケージの複数のバージョンが入っていれば、バージョンごとに木が出る。次の例は `ms-legacy@npm:ms@2.0.0` を足して、`ms` を二つのバージョンで入れたものである。

```console
$ pnpm why ms
ms@2.0.0
└── hello@1.0.0 (dependencies)

ms@2.1.3
└─┬ debug@4.4.3
  └── hello@1.0.0 (dependencies)

Found 2 versions of ms
```

脆弱性の報告されたパッケージがどの依存から来ているかを調べるときにも、`pnpm why` を使う（[「`pnpm audit`: 脆弱性のある依存を探す」](audit.md)）。
