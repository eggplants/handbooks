# 動作環境

ビルドして入れる GNU coreutils と、バイナリを落としてくる uutils では、前提がまるで違う。

## GNU coreutils

ビルドに必要なのは、C コンパイラーと `make` である。tarball には `configure` が入っているので、autotools は要らない。Git から取得したソースでは、`./bootstrap` で gnulib を取り込み、autoconf や automake などでビルドの準備をする。

9.12 の `DEPENDENCIES` に、ライブラリの前提が挙がっている。どれもなくてもビルドは通るが、機能が欠ける。

| ライブラリ | 欠けたときに起きること |
|---|---|
| systemd | Linux の systemd 環境で `who`、`users`、`pinky` がログイン情報を読めない |
| libselinux | `chcon`、`runcon` が作られず、ファイル操作がセキュリティコンテキストを扱わない |
| libacl、libattr | `cp` などが ACL を引き継がない |
| GMP | `expr`、`basenc`、`factor` が多倍長演算の最適化を受けられない（GMP は任意） |

GNU 版は C で書かれているので、特別なランタイムは要らない。

## uutils

リリースには、次の環境向けのビルド済みバイナリが付く（0.13.0）。

| 種類 | ターゲット |
|---|---|
| Linux | `x86_64` と `aarch64` と `i686` は glibc 版（`gnu`）と `musl` 版、`arm` は glibc 版のみ（`gnueabihf`）、`riscv64gc` は `musl` 版のみ |
| Windows | `x86_64`、`i686`、`aarch64` の MSVC 版 |
| WebAssembly | `wasm32-wasip1`、`wasm32-wasip2` |

macOS と FreeBSD はパッケージマネージャー経由で入れる。CI で全コマンドを試験する「Tier 1」には、Linux、macOS、Windows、FreeBSD、OpenBSD、Android、wasm32 が入る。すべてのコマンドが全 OS で動くわけではなく、たとえば `chgrp` は Windows では使えない。

glibc 版のバイナリは新しい glibc を要求する。手元の Ubuntu 24.04 のコンテナで 0.13.0 の glibc 版を動かしたところ、`libm.so.6: version 'GLIBC_2.43' not found` で起動に失敗した。古いディストリビューションでは `musl` 版を使うか、ソースからビルドする。
