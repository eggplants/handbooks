# `--generate`: 補完と man ページを生成する

`rg` にはシェルの補完スクリプトと、man ページを出力する機能がある。`--generate` に、生成するものの種類を渡す。

| 種類 | 内容 |
|---|---|
| `man` | man ページ |
| `complete-bash` | Bash の補完 |
| `complete-zsh` | Zsh の補完 |
| `complete-fish` | Fish の補完 |
| `complete-powershell` | PowerShell の補完 |
| `complete-nushell` | Nushell の補完 |

```console
$ rg --generate complete-bash | head -4
_rg() {
  local i cur prev opts cmds
  COMPREPLY=()
  cur="${COMP_WORDS[COMP_CWORD]}"
$ rg --generate foo; echo "exit=$?"
rg: error parsing flag --generate: choice 'foo' is unrecognized
exit=2
```

以下に、Bash、Zsh、Fish の入れ方を示す。PowerShell と Nushell は、出力をファイルに保存して、各シェルの設定から読み込む。GitHub のリリースのアーカイブにも、これらのファイルが同梱されている（[「`rg` の導入」](../intro/install.md)）。

## Bash

```sh
dir="${XDG_CONFIG_HOME:-$HOME/.config}/bash_completion"
mkdir -p "$dir"
rg --generate complete-bash > "$dir/rg.bash"
```

## Zsh

`_rg` というファイルを、`fpath` の通ったディレクトリに置く。

```sh
dir="$HOME/.zsh-complete"
mkdir -p "$dir"
rg --generate complete-zsh > "$dir/_rg"
```

`~/.zshrc` に、そのディレクトリを `fpath` へ足す行を書く。

```sh
fpath=($HOME/.zsh-complete $fpath)
```

## Fish

```sh
dir="${XDG_CONFIG_HOME:-$HOME/.config}/fish/completions"
mkdir -p "$dir"
rg --generate complete-fish > "$dir/rg.fish"
```

## man ページ

パッケージマネージャーで入れていれば、`man rg` で読める。入っていなければ、`rg` が生成した man ページを、`man` に直接渡せる。

```console
$ rg --generate man | head -3
.TH RG 1 2026-11-22 "16.0.0 (rev 669cb4c755)" "User Commands"
.
.
```

```console
$ mkdir -p man/man1
$ rg --generate man > man/man1/rg.1
$ MANPATH="$PWD/man" man rg
```

man ページの、各オプションの説明は `rg --help` の出力と同じ内容である。1 行ずつの要約は `rg -h` で見られる。
