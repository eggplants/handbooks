# `gawk` の導入

Linux のディストリビューションには、gawk が最初から入っているものと、入っていないものがある。パッケージマネージャーで入れるのがもっとも手軽で、特定のバージョンがほしいときはソースからビルドする。

## パッケージマネージャー

| 環境 | コマンド |
|---|---|
| Debian、Ubuntu | `sudo apt install gawk` |
| macOS（Homebrew） | `brew install gawk` |

パッケージのバージョンはディストリビューションの更新方針で決まり、最新とは限らない。この本を書いた環境の Ubuntu では、`apt` が選ぶ gawk は 5.3.2 だった。Homebrew の formula の名前は `gawk` で、本書の執筆時点のバージョンは 5.4.2 だった。

`--csv` は 5.3.0 以降、`@nsinclude` と既定の正規表現エンジンの変更は 5.4.0 以降の機能である。パッケージの gawk が古いときは、`gawk --version` で確かめる。

## ソースからビルドする

配布物は <https://ftp.gnu.org/gnu/gawk/> にある。`gawk-5.4.2.tar.gz` と `gawk-5.4.2.tar.xz` が置かれている。展開して、`configure` と `make` で作る。

```console
$ tar xf gawk-5.4.2.tar.xz
$ cd gawk-5.4.2
$ ./configure --prefix="$HOME/.local"
$ make
$ make check
$ make install
```

`--prefix` で、入れる場所を決める。`make check` は、同梱のテストスイートを実行する。次のライブラリがあると、`configure` が見つけて機能を有効にする。

- GMP と MPFR: `-M` / `--bignum` で使う任意精度の計算
- GNU Readline: `--debug` のデバッガの行編集

## 入ったことを確かめる

`gawk --version` で、バージョンと、MPFR を使えるかなどが分かる。

```console
$ gawk --version | head -1
GNU Awk 5.4.2, API 4.1, PMA Avon 8-g1, (GNU MPFR 4.2.2, GNU MP 6.3.0)
$ gawk 'BEGIN { print "hello, gawk" }'
hello, gawk
```

`BEGIN` のプログラムは入力を読む前に一度だけ実行される。入力ファイルを渡さなくても、この例は終わる。

## マニュアル

パッケージで入れた gawk のマニュアルは、`man gawk` で読める。完全な説明は Info 形式の `info gawk` か、Web の <https://www.gnu.org/software/gawk/manual/gawk.html> にある。
