# 動作環境

自分のマシンに gawk が入っているかを、まず確かめる。

```console
$ command -v gawk >/dev/null && echo "gawk は入っている" || echo "gawk は入っていない"
gawk は入っている
```

## 対応する環境

gawk は Unix 系 OS（Linux、macOS、BSD、Solaris など）で動く。GNU Autoconf と Automake で configure する作りなので、C コンパイラのある環境ならソースからビルドできる。配布物の `README_d` ディレクトリには AIX、FreeBSD、macOS、Solaris、WSL、z/OS、Alpine Linux のような環境ごとの注意書きがある。

Unix 系以外では MS-Windows 用の `pc` ディレクトリと、OpenVMS 用の `vms` ディレクトリが配布物に入っている。

## 必要なものと、あるとよいもの

ソースからビルドするときに必要なのは、C コンパイラと `make` である。文法ファイル `awkgram.y` を書き換えるのでなければ、Bison はいらない。Bison が生成した `awkgram.c` が配布物に入っているからである。

次の機能は、ライブラリがあるときだけ有効になる。

| 機能 | 必要なもの |
|---|---|
| `-M` / `--bignum`: 任意精度の計算 | GMP と MPFR |
| `--debug`: 対話型デバッガの行編集 | GNU Readline |
| `@load`: 動的な拡張ライブラリ | 動的ライブラリを読み込める OS（`--disable-extensions` で無効にできる） |

この三つはどれも、`configure` が使えるかを調べて、使えれば有効にする。

## 日本語を扱うときの環境

文字数を数える `length()` や、`substr()` のような関数は、ロケールが UTF-8 のときに文字単位で動く。ロケールを `C` にすると、バイト単位になる。

```console
$ echo "あいう" | LC_ALL=C.UTF-8 gawk '{ print length($0) }'
3
$ echo "あいう" | LC_ALL=C gawk '{ print length($0) }'
9
```

日本語を含むテキストを扱うシェルでは、`LANG=ja_JP.UTF-8` や `LANG=C.UTF-8` のように UTF-8 のロケールを設定しておく。
