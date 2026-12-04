# coreutils の導入

多くの Linux ではすでに入っている。入れ直す理由が生まれるのは、新しいバージョンがほしいとき、macOS で GNU のコマンドを使いたいとき、uutils を試したいときである。

まず、手元のコマンドがどの実装かを確かめる。

```console
$ ls --version | head -1
ls (GNU coreutils) 9.12
$ type -a ls
ls is /usr/local/bin/ls
ls is /usr/bin/ls
ls is /bin/ls
```

`--version` の 1 行目の括弧の中が `GNU coreutils` か `uutils coreutils` かで、実装が分かる。

## ソースからビルドする

GNU の tarball は <https://ftp.gnu.org/gnu/coreutils/> にある。本書の実行例は次の手順で `/usr/local` に入れたものである。

```console
$ tar xf coreutils-9.12.tar.xz
$ cd coreutils-9.12
$ ./configure --prefix=/usr/local
$ make
$ sudo make install
```

## パッケージマネージャーで入れる

| 環境 | GNU | uutils |
|---|---|---|
| Debian、Ubuntu | 標準で入っている。Ubuntu 26.04 では `gnu-coreutils` パッケージ | `apt install rust-coreutils` |
| Homebrew | `brew install coreutils`（9.12）。macOS にも同名のコマンドがあるものと、`dir`、`dircolors`、`vdir` は`g` を前置した名前で入る（`gls`、`gsort` など） | `brew install uutils-coreutils`（0.13.0） |
| Windows | 扱わない | `winget install uutils.coreutils`、`scoop install uutils-coreutils` |
| Cargo | なし | `cargo install coreutils --features unix --locked` |

Homebrew の formula は、`libexec/gnubin` ディレクトリも用意している。`PATH="$HOMEBREW_PREFIX/opt/coreutils/libexec/gnubin:$PATH"` のように先頭に置くと、前置なしの名前で使える。

## 入ったことを確かめる

```console
$ ls --version | head -1
ls (GNU coreutils) 9.12
$ sort --version | head -1
sort (GNU coreutils) 9.12
```

複数の実装が入っているときは、`type -a` で、PATH のどの順番で見つかるかを見る。シェルのキャッシュが古い名前を覚えているときは、`hash -r` を実行する。
