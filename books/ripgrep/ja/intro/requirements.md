# 動作環境

ripgrep は Linux、macOS、Windows で動く。GitHub のリリースページには、次の組み合わせのバイナリが置かれている。

| OS | CPU |
|---|---|
| Linux | x86_64、i686、aarch64、armv7、riscv64、s390x |
| macOS | x86_64、aarch64（Apple シリコン） |
| Windows | x86_64、i686、aarch64 |

Linux 向けには glibc に依存する `gnu` 版と、静的にリンクされた `musl` 版がある（x86_64 と aarch64 の両方にある）。musl 版は手元の glibc のバージョンに関係なく動く。実行例を採った環境は x86_64 の musl 版である。

FreeBSD、OpenBSD、NetBSD、Haiku は、各 OS のパッケージとして配布されている。上の表にない環境ではソースからビルドする。

## 外部のコマンド

通常の検索に外部のコマンドは要らない。外部のコマンドが必要になるのは、次の二つの機能を使うときだけである。

- `-z` で圧縮ファイルを検索するとき: ファイルの形式に応じて `gzip`、`bzip2`、`xz`、`lz4`、`brotli`、`zstd`、`uncompress` のどれかを `PATH` から探して呼び出す。`rg` 自身は解凍の処理を持たず、この外部のコマンドに任せるためである。
- `--pre` で検索の前にファイルを変換するとき: 指定したコマンドを実行する。

詳しくは[「`-z`: 圧縮ファイルを検索する」](../preprocess/search-zip.md)と[「`--pre` / `--pre-glob`: 任意のコマンドで変換する」](../preprocess/pre.md)にある。

## ソースからビルドするとき

ビルドには Rust のコンパイラ 1.96 以降が要る。リポジトリの `Cargo.toml` に `rust-version = "1.96"` と書かれている。PCRE2 を組み込むには、`cargo build --release --features pcre2` のように `pcre2` の機能を有効にする。システムに PCRE2 のライブラリがあればそれにリンクし、なければ C コンパイラでソースからビルドして静的にリンクする。
