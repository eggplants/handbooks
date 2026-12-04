# `sed` の導入

多くの Linux ではすでに入っている。まず `sed --version` を実行してみるのが早い。

## パッケージマネージャー

Debian 系と Ubuntu では、`sed` パッケージが標準で入っている。Alpine Linux は BusyBox の sed が入るので、GNU 版が要るときは `apk add sed` で入れる。

macOS では Homebrew の `gnu-sed` を使う。

```console
$ brew install gnu-sed
```

Homebrew の formula（4.10 を配布している）は、GNU sed を `sed` ではなく `gsed` という名前で入れる。`sed` という名前で GNU 版を呼びたいときは、formula が案内するとおり、`gnubin` のディレクトリを `PATH` の先頭に足す。

```sh
# ~/.zshrc や ~/.bashrc に書く
PATH="$HOMEBREW_PREFIX/opt/gnu-sed/libexec/gnubin:$PATH"
```

## ソースからビルドする

配布元の <https://ftp.gnu.org/gnu/sed/> から tarball を取って、ビルドする。

```console
$ curl -O https://ftp.gnu.org/gnu/sed/sed-4.10.tar.xz
$ tar xf sed-4.10.tar.xz
$ cd sed-4.10
$ ./configure --prefix="$HOME/.local"
$ make
$ make install
```

Git のリポジトリから作る場合は、`README-hacking` にあるとおり、先に `./bootstrap` を実行して `configure` を作る。ふつうに使うだけなら、tarball のほうが手軽である。

## 入ったことの確かめ方

```console
$ sed --version | head -1
sed (GNU sed) 4.10
```

先頭行が `sed (GNU sed)` で始まれば GNU 版である。`make install` で入るのは、実行ファイルと man、info だけで、シェルの補完スクリプトは含まれない。`man sed` には短い使い方が、`info sed` には完全なマニュアルがある。`sed --help` でも、オプションの一覧を見られる。
