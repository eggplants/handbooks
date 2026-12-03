# 動作環境

mise は単体の実行ファイルで、動かすのにランタイムはいらない。ただし、何をさせるかによって、ほかのコマンドが必要になる。

## OS と CPU

公式のリリースには、次の組み合わせの実行ファイルがある。

| OS | CPU |
|---|---|
| Linux | x64、arm64、armv7 |
| macOS | x64、arm64 |
| Windows | x64、arm64 |

Linux 向けには glibc に動的リンクしたものと、musl に静的リンクしたものの二種類がある。glibc 版は glibc 2.18 以降が必要になる。Alpine Linux のような musl の環境や、glibc が古い環境では musl 版を使う。

本書の実行例は Linux（x64）で動かした。macOS でも同じコマンドが使える。Windows では設定ファイルやデータの置き場所と、シェルへの組み込み方が異なる。

## シェル

シェルへの組み込み（`mise activate`）に対応しているのは、bash、zsh、fish、PowerShell、Nushell、Xonsh、Elvish である。組み込みは必須ではなく、`mise exec` と `mise run` はどのシェルからでも使える。本書の実行例は bash で動かした。

## そのほかに必要になるコマンド

| すること | 必要なもの | 理由 |
|---|---|---|
| インストールスクリプトで導入する | `curl` か `wget`、`tar`、`sha256sum` か `shasum` | 実行ファイルをダウンロードし、チェックサムを確かめて展開する |
| `npm:` のツールを動かす | Node.js | インストールは mise に組み込まれたインストーラーが行うが、入ったツールの実行には Node.js が要る。mise で入れた Node.js でよい |
| `cargo:` のツールを入れる | Rust | ソースからビルドする |
| dotfiles の履歴を取る、共有する | Git | 履歴を Git リポジトリとして保存し、共有先とも Git でやり取りする |
| `[bootstrap.repos]` でリポジトリをクローンする | Git | `git clone` を呼び出す |
| `[bootstrap.packages]` でパッケージを入れる | `apt` や Homebrew などのパッケージマネージャーと、多くの場合 `sudo` | mise はパッケージマネージャーのコマンドを組み立てて実行する |

`node` や `python` のような言語処理系は多くの場合、ビルド済みの実行ファイルをダウンロードして展開する。コンパイラを用意する必要はない。
