# `mise` の導入

導入の方法は公式のインストールスクリプトを使うか、OS のパッケージマネージャーを使うかの二つに分かれる。公式のドキュメントは、macOS と Linux ではインストールスクリプトを勧めている。公式のリリースの実行ファイルがそのまま入り、`mise self-update` で更新できるためである。

一台のマシンには一つの方法だけで入れる。二つの方法で入れた `mise` が両方とも `PATH` にあると、古いほうが使われ続けることがある。

## インストールスクリプト

```console
$ curl -fsSL https://mise.run | sh
```

スクリプトは実行ファイルを `~/.local/bin/mise` に置く。バージョンを指定しなければ、公開から 24 時間以上たった最新の安定版が選ばれる。決まったバージョンを入れるときは、`MISE_VERSION` を渡す。

```console
$ curl -fsSL https://mise.run | MISE_VERSION=v2026.11.14 sh
mise: installing mise...
######################################################################## 100.0%
mise: installed successfully to /home/alice/.local/bin/mise
mise: run `/home/alice/.local/bin/mise --help` to get started
$ ~/.local/bin/mise --version
2026.11.14 linux-x64 (2026-11-24)
```

`~/.local/bin` が `PATH` に入っていない環境ではシェルに組み込むまで `~/.local/bin/mise` とパスで呼び出す。置き場所を変えるときは `MISE_INSTALL_PATH` に実行ファイルのパスを渡す。

Windows では PowerShell で次を実行する。

```console
> irm https://mise.run/powershell | iex
```

## Homebrew

```console
$ brew install mise
```

Homebrew の formula は mise をソースからビルドする。公式のドキュメントは、公式の実行ファイルよりも遅く、リリースが届くのにも時間がかかると注意している。シェルの補完は formula が一緒に入れる。

## apt

Debian 11 以降と Ubuntu 22.04 以降では、`extrepo` で mise のリポジトリを有効にして入れる。

```console
$ sudo apt install -y extrepo
$ sudo extrepo enable mise
$ sudo apt update
$ sudo apt install -y mise
```

## そのほかの方法

| 方法 | コマンド |
|---|---|
| dnf（Fedora 43 以降、RHEL 10 系） | `sudo dnf copr enable jdxcode/mise` のあと `sudo dnf install mise` |
| pacman | `sudo pacman -S mise` |
| apk | `apk add mise` |
| MacPorts | `sudo port install mise` |
| winget | `winget install jdx.mise` |
| Scoop | `scoop install mise` |
| Cargo | `cargo install --locked mise` |

パッケージマネージャーで入れた mise は、そのパッケージマネージャーで更新する。winget のように、新しいリリースが届くまで数日かかるものもある。

## 入ったことを確かめる

```console
$ mise --version
2026.11.14 linux-x64 (2026-11-24)
```

設定の全体を点検するには `mise doctor` を使う。導入した直後は、シェルに組み込んでいないことが問題として一つ報告される。組み込みは[「`mise activate`: シェルに組み込む」](../basics/activate.md)で行うので、ここではそのままでよい。

## シェルの補完

`mise completion <シェル> --install` は、補完のスクリプトをそのシェルが探す場所に書く。

```console
$ mise completion bash --install
installing to ~/.local/share/bash-completion/completions/mise
note: bash loads this on demand through bash-completion, which has to be installed and sourced by your shell for it to be read at all.
```

bash では出力の注意書きのとおり、bash-completion パッケージが入っていて、シェルから読み込まれている必要がある。zsh では、`fpath` に足す一行が表示されるので、それを `~/.zshrc` に書く。Homebrew や apt のパッケージで入れた場合は、bash、zsh、fish の補完が最初から入っている。

## 更新と削除

インストールスクリプトで入れた mise は、`mise self-update` で更新する。`mise upgrade` は名前が似ているが、更新するのは mise で入れたツールであって、mise 自身ではない。

削除するときは、先に `mise implode --dry-run` で消されるものを確かめる。

```console
$ mise implode --dry-run
rm -rf /home/alice/.cache/mise
rm -rf /home/alice/.local/bin/mise
rm -rf /home/alice/.local/state/mise
```

`mise implode` は、実行ファイル、インストールしたツール、キャッシュ、状態を消す。上の例は何もインストールしていない状態で実行したので、ツールの置き場所（`~/.local/share/mise`）は出ていない。設定ディレクトリ（`~/.config/mise`）は、`--config` を付けないかぎり残る。シェルの設定ファイルに書いた `mise activate` の行は、自分で消す。
