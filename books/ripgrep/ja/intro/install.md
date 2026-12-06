# `rg` の導入

`rg` を入れる方法はパッケージマネージャーを使う方法と、公式のバイナリを置く方法に分かれる。どの方法でも、入ったあとに `rg --version` でバージョンと、PCRE2 が使えるかを確かめる。

## GitHub のリリース

リリースページ <https://github.com/BurntSushi/ripgrep/releases> には、OS と CPU ごとのアーカイブが置かれている。Linux の x86_64 なら、`ripgrep-16.0.0-x86_64-unknown-linux-musl.tar.gz` を展開する。

```console
$ cd ~
$ tar xzf ripgrep-16.0.0-x86_64-unknown-linux-musl.tar.gz
$ ls ripgrep-16.0.0-x86_64-unknown-linux-musl
COPYING	 LICENSE-MIT  README.md	 UNLICENSE  complete  doc  rg
$ ls ripgrep-16.0.0-x86_64-unknown-linux-musl/complete ripgrep-16.0.0-x86_64-unknown-linux-musl/doc
ripgrep-16.0.0-x86_64-unknown-linux-musl/complete:
_rg  _rg.ps1  rg-completions.nu	 rg.bash  rg.fish

ripgrep-16.0.0-x86_64-unknown-linux-musl/doc:
CHANGELOG.md  FAQ.md  GUIDE.md	rg.1
```

アーカイブには実行ファイル `rg` のほかに、man ページ（`doc/rg.1`）と各シェルの補完スクリプト（`complete/`）が入っている。`rg` を `PATH` の通ったディレクトリに置けば使える。

```console
$ sudo install -m 755 ripgrep-16.0.0-x86_64-unknown-linux-musl/rg /usr/local/bin/rg
```

Debian 系の Linux には `.deb` のパッケージも置かれている（`ripgrep_16.0.0-1_amd64.deb`）。

## Homebrew

```console
$ brew install ripgrep
```

Homebrew の formula は `homebrew-core` にあり、公開されているバージョンは 16.0.0 である。formula は PCRE2 に依存している。

## `mise`

```console
$ mise use -g ripgrep
```

`mise` はリリースのバイナリ（Linux の x86_64 では `gnu` 版）を取得して `PATH` に載せる。`ripgrep@16.0.0` のようにバージョンを指定すれば固定できる。

## Cargo

```console
$ cargo install ripgrep
```

crates.io の `ripgrep` を、手元でビルドして入れる。Rust 1.96 以降が要る。PCRE2 を使いたいときは `--features pcre2` を付ける。ビルドした実行ファイルにはデバッグ情報が入っていて、大きく見える。小さくするには `strip` をかける。`cargo binstall ripgrep` なら、GitHub のバイナリをそのまま取得する。

## `apt`

```console
$ sudo apt install ripgrep
```

Debian と Ubuntu の公式リポジトリにある。ただし、バージョンは ripgrep のリリースから遅れる。Ubuntu 26.04 で `apt` が入れるのは 15.1.0 で、本書が扱う 16.0.0 で足されたオプション（`-G` や `--in`）はまだ使えない。古いバージョンでオプションが「認識されない」と言われたときは、`rg --version` でバージョンを確かめる。

## そのほかのパッケージマネージャー

公式の README が案内しているものを表にまとめる。パッケージの名前はどれも `ripgrep` である。

| 環境 | コマンド |
|---|---|
| MacPorts | `sudo port install ripgrep` |
| Chocolatey | `choco install ripgrep` |
| Scoop | `scoop install ripgrep` |
| winget | `winget install BurntSushi.ripgrep.MSVC` |
| Arch Linux | `sudo pacman -S ripgrep` |
| Fedora | `sudo dnf install ripgrep` |
| openSUSE | `sudo zypper install ripgrep` |
| Gentoo | `sudo emerge sys-apps/ripgrep` |
| Nix | `nix-env --install ripgrep` |
| Void Linux | `sudo xbps-install -Syv ripgrep` |
| FreeBSD | `sudo pkg install ripgrep` |
| OpenBSD | `doas pkg_add ripgrep` |

## 入ったことを確かめる

`rg --version` は、バージョンと、ビルドに組み込まれた機能を出力する。

```console
$ rg --version
ripgrep 16.0.0 (rev 669cb4c755)

features:+pcre2
simd(compile):+SSE2,-SSSE3,-AVX2
simd(runtime):+SSE2,+SSSE3,+AVX2

PCRE2 10.45 is available (JIT is available)
```

`features:` の行に `+pcre2` があれば、`-P` が使える。`-pcre2` なら、PCRE2 なしでビルドされていて、`-P` を付けるとエラーになる（[「`-P`: 先読みと後方参照を使う」](../pattern/pcre2.md)）。`simd` の行は、SIMD 命令を使った高速化が、ビルド時と実行時にそれぞれ使えるかを示している。

シェルの補完と man ページの入れ方は、[「`--generate`: 補完と man ページを生成する」](../shell/completion.md)にある。
