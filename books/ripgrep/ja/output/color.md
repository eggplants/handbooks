# `--color` / `--colors`: 色を決める

色に関するオプションは 2 つに分かれている。`--color` は色を付けるかどうか、`--colors` は付ける色を決める。

## `--color`: 色を付けるかどうか

| 値 | 内容 |
|---|---|
| `auto` | 出力先が端末のときだけ付ける（初期設定） |
| `never` | 付けない |
| `always` | 出力先に関係なく付ける |
| `ansi` | `always` と同じだが、Windows のコンソールでも ANSI のエスケープシーケンスを出力する |

`auto` のときも、端末ではあっても、次の場合は色を付けない。環境変数 `TERM` が未設定か `dumb` のとき、環境変数 `NO_COLOR` が（値によらず）設定されているとき、`--vimgrep` や `--json` のように、色を必要としないオプションを指定したときである。パイプの先に色付きの出力を流したいときは、`always` を使う。

```console
$ rg --color=always -n TODO README.md | cat -v
^[[0m^[[32m15^[[0m:^[[0m^[[1m^[[31mTODO^[[0m: document the server mode.
```

`cat -v` は、見えないエスケープシーケンスを `^[` で表示する。初期設定では、パスが紫、行番号が緑、一致した部分が赤の太字になる。

## `--colors`: 色の設定

`--colors` は、`種類:属性:値` の形で指定する。何度も指定でき、指定の順に反映される。

| 項目 | 値 |
|---|---|
| 種類 | `path`（パス）、`line`（行番号）、`column`（桁）、`match`（一致した部分）、`highlight`（一致した行の、一致していない部分） |
| 属性 | `fg`（文字色）、`bg`（背景色）、`style`（装飾） |
| 色 | `red`、`blue`、`green`、`cyan`、`magenta`、`yellow`、`white`、`black` |
| 装飾 | `bold`、`nobold`、`intense`、`nointense`、`underline`、`nounderline`、`italic`、`noitalic` |

色は名前のほかに、0 から 255 の数（256 色）や、`R,G,B` の 3 つの数（True Color）でも指定できる。数は 10 進数でも、`0x` で始まる 16 進数でもよい。

`種類:none` と書くと、その種類の色と装飾をすべて消す。初期設定の装飾の上に重ねたくないときに、先に `none` を指定する。

```console
$ rg --color=always --colors 'match:none' --colors 'match:fg:magenta' --colors 'match:style:underline' TODO README.md | cat -v
^[[0m^[[4m^[[35mTODO^[[0m: document the server mode.
$ rg --color=always --colors 'match:bg:0x33,0x66,0xff' TODO README.md | cat -v
^[[0m^[[1m^[[31m^[[48;2;51;102;255mTODO^[[0m: document the server mode.
```

存在しない種類を指定すると、エラーになる。

```console
$ rg --colors 'foo:bar' TODO README.md; echo "exit=$?"
rg: error parsing flag --colors: unrecognized output type 'foo'. Choose from: path, line, column, match, highlight.
exit=2
```

色は毎回指定するよりも、設定ファイルに書いておくのが向いている（[「`RIPGREP_CONFIG_PATH`: 設定ファイルを読み込む」](../config/rc-file.md)）。

## `highlight`: 一致していない部分を強調する

`highlight` は、一致した行のうち、一致していない部分の色である。前後の行や `--passthru` で出力される行と、一致した行を見分けたいときに使う。

```console
$ rg --colors 'highlight:bg:yellow' --colors 'highlight:fg:black' -C 1 TODO
```
