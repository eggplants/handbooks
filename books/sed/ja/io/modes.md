# `--posix` / `--sandbox`: 動作を制限する

## `--posix`: GNU の拡張を無効にする

`--posix` は GNU sed の拡張をすべて無効にして、POSIX の仕様に近い動作にする。ほかの実装でも動くスクリプトを書くときに、拡張を使っていないかを確かめられる。

```console
$ echo 'aaa' | sed 's/a\+/X/'
X
$ echo 'aaa' | sed --posix 's/a\+/X/'
sed: warning: using "\+" in the 's' command is not portable
aaa
```

拡張が無効になったので、2 つ目の例の `\+` は、`+` という文字として扱われ、`aaa` には一致しない。4.10 は移植できない `\+` を使ったことを、警告で知らせる。拡張のコマンドもエラーになる。

```console
$ echo x | sed --posix 'F'
sed: -e expression #1, char 1: unknown command: 'F'
```

`--posix` は `N` が最後の行で出力せずに終わる挙動（[「`n` / `N` / `D` / `P`: 複数行を扱う」](../hold/multiline.md)）のように、POSIX と食い違う GNU の挙動も、POSIX に合わせる。

## `POSIXLY_CORRECT`: POSIX と食い違う挙動だけを合わせる

環境変数 `POSIXLY_CORRECT` を設定すると、GNU の拡張のうち、POSIX と食い違うものだけが、POSIX の挙動になる。拡張の構文はそのまま使える。

```console
$ seq 3 | POSIXLY_CORRECT=1 sed N
1
2
```

## `--sandbox`: ファイルとコマンドの実行を禁止する

`--sandbox` を付けると、`e`、`r`、`w` のコマンド（と、それらに対応する `R`、`W`、`s` のフラグ `e`、`w`）を含むスクリプトは、実行前に拒否される。sed がコマンドラインで指定した入力ファイルだけを読み、外部のプログラムを実行しないことを保証できる。

```console
$ echo x | sed --sandbox 'w out'
sed: -e expression #1, char 1: e/r/w commands disabled in sandbox mode
$ echo x | sed --sandbox 's/x/y/'
y
```

ユーザーが入力したスクリプトを実行するシステムでは、スクリプトの出所に注意し、`--sandbox` を付ける。ただし `-i` は禁止されない。入力のファイルを書き換える操作は、sandbox の中でも、できる。
