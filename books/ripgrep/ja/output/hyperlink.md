# `--hyperlink-format`: パスをリンクにする

結果のパスをクリックして、エディターで開きたい。OSC 8 というエスケープシーケンスに対応した端末なら、`rg` が出力するパスをリンクにできる。`--hyperlink-format` に、リンクの書式を渡す。

初期設定では、リンクは付かない。書式にはリンクの先を組み立てる変数を使う。

| 変数 | 内容 |
|---|---|
| `{path}` | 一致したファイルの絶対パス |
| `{host}` | ホスト名 |
| `{line}` | 行番号（なければ 1） |
| `{column}` | 桁番号（なければ 1） |
| `{wslprefix}` | WSL のディストリビューション名を含む接頭辞 |

よく使うエディターの書式には、別名がある。

| 別名 | 内容 |
|---|---|
| `default`、`file` | `file://` のリンク |
| `kitty` | 行番号つきの `file://` のリンク |
| `vscode`、`vscode-insiders`、`vscodium` | VS Code の系統の `vscode://` のリンク |
| `cursor`、`zed` | Cursor、Zed のリンク |
| `macvim`、`textmate`、`grep+` | MacVim、TextMate、grep+ のリンク |
| `none` | リンクを付けない |

```console
$ rg --hyperlink-format=vscode --color=always -n --column -H TODO README.md | cat -v
^[]8;;vscode://file/home/alice/acme/README.md:15:1^[\^[[0m^[[35mREADME.md^[[0m:^[[0m^[[32m15^[[0m:^[[0m1^[[0m^[]8;;^[\:^[[0m^[[1m^[[31mTODO^[[0m: document the server mode.
```

`^[]8;;` から始まる部分がリンクを表すエスケープシーケンスである。リンクの先が `vscode://file/home/alice/acme/README.md:15:1` になっている。

## リンクが付く条件

リンクは、色が有効で、出力にパスが含まれているときにだけ付く。`rg PATTERN file` のように、ファイルを 1 つだけ指定すると、パスが出力されないので、リンクも付かない。`-H` でパスを出す。パイプの先や `NO_COLOR` の設定では色と一緒にリンクも消える。

## `--hostname-bin`: ホスト名を決める

`{host}` は、既定ではシステムのホスト名になる。`--hostname-bin` に、ホスト名を出力するコマンドを渡すと、その出力を使う。

```console
$ rg --hyperlink-format='file://{host}{path}#{line}' --hostname-bin ./hostname.sh --color=always -n -H TODO README.md | cat -v
^[]8;;file://example.com/home/alice/acme/README.md#15^[\^[[0m^[[35mREADME.md^[[0m:^[[0m^[[32m15^[[0m^[]8;;^[\:^[[0m^[[1m^[[31mTODO^[[0m: document the server mode.
```
