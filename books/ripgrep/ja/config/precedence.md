# 設定ファイルとコマンドラインの優先順位

設定ファイルに `--max-columns=20` と書いてあるが、いま実行する 1 回の検索だけは長い行もそのまま見たい。コマンドラインで、設定を上書きする。

設定ファイルの内容はコマンドラインの引数の前に足される。同じ意味のオプションが重なったときは、あとに書いたものが優先されるので、コマンドラインの指定が設定ファイルを上書きする。

```console
$ mkdir -p ~/.config/ripgrep
$ printf -- '--smart-case\n--max-columns=20\n' > ~/.config/ripgrep/rc
$ export RIPGREP_CONFIG_PATH=$HOME/.config/ripgrep/rc; rg todo README.md
15:[Omitted long line with 1 matches]
$ export RIPGREP_CONFIG_PATH=$HOME/.config/ripgrep/rc; rg -M0 todo README.md
15:TODO: document the server mode.
```

1 つ目は設定ファイルの `--max-columns=20` で、長い行が省かれた。2 つ目は、コマンドラインの `-M0`（長さの制限なし）が、設定ファイルの指定を上書きした。どちらも、設定ファイルの `--smart-case` が効いているので、小文字の `todo` が大文字の `TODO` に一致している。

## 反対の意味のオプションで取り消す

設定ファイルに書いた「有効にする」型のオプションは、コマンドラインから、反対の意味のオプションで取り消せる。

| 設定ファイル | 取り消すオプション |
|---|---|
| `--smart-case` | `-s`、`-i` |
| `--hidden` | `--no-hidden` |
| `--max-columns=N` | `-M0` |
| `--encoding=X` | `--no-encoding` |

```console
$ printf -- '--smart-case\n' > ~/.config/ripgrep/rc
$ export RIPGREP_CONFIG_PATH=$HOME/.config/ripgrep/rc; rg -s todo README.md; echo "exit=$?"
exit=1
```

`-s` が `--smart-case` を取り消して、大文字と小文字を区別したので、`todo` は一致しなかった。

多くのオプションには、`--no-` を付けた反対のオプションがある。どのオプションが何を上書きするかは、`rg --help` の、各オプションの説明に書かれている。

## `--no-config`: 設定ファイルを読まない

`--no-config` を付けると、`RIPGREP_CONFIG_PATH` が設定されていても、設定ファイルを読まない。設定が原因で結果が変わっているのかを切り分けるときや、スクリプトの中で、利用者の設定に左右されない `rg` を呼びたいときに使う。

```console
$ export RIPGREP_CONFIG_PATH=$HOME/.config/ripgrep/rc; rg --no-config todo README.md; echo "exit=$?"
exit=1
```

`--no-config` は、将来の `rg` がほかの方法で設定を読むようになっても、それらも含めて読まないことを保証するためのオプションである。
