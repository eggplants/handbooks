# `mise activate`: シェルに組み込む

ここまでは、コマンドを実行するたびに `mise exec --` を前に付けてきた。対話的に作業するシェルでは、これは面倒である。`node` と打てばそのプロジェクトの Node.js が動き、ディレクトリを出たら元に戻ってほしい。この切り替えを行うのが、シェルへの組み込み（アクティベーション）である。

## シェルの設定に一行足す

bash では `~/.bashrc` に次の一行を足す。

```console
$ echo 'eval "$(mise activate bash)"' >> ~/.bashrc
```

zsh と fish では次のようにする。

```sh
# zsh: ~/.zshrc に書く
eval "$(mise activate zsh)"
```

```sh
# fish: ~/.config/fish/config.fish に書く
mise activate fish | source
```

`mise` が `PATH` にない環境では `mise` の部分を `~/.local/bin/mise` と書く。組み込んだあとは、mise が自分の置き場所を `PATH` に足す。設定を足したら、新しいシェルを開く。

## ディレクトリを移ると切り替わる

新しいシェルで、プロジェクトに入る。

```console
$ cd ~/src/hello
$ node --version
v24.22.3
$ echo $NODE_ENV
development
$ which node
/home/alice/.local/share/mise/installs/node/24/bin/node
```

`mise exec` を付けなくても、`[tools]` の Node.js が動き、`[env]` の変数が設定されている。`which` の結果から、`PATH` にツールのディレクトリが足されたことが分かる。

プロジェクトを出ると、どちらも元に戻る。

```console
$ cd ..
$ node --version
mise ERROR No version is set for shim: node. Run `mise use -g node@24.22.3` to set a default, or `mise x node@24.22.3 -- node` to run it once.
mise ERROR Version: 2026.11.14 linux-x64 (2026-11-24)
mise ERROR Run with --verbose or MISE_VERBOSE=1 for more information
$ echo "NODE_ENV=[$NODE_ENV]"
NODE_ENV=[]
```

`NODE_ENV` は空になった。`node` は、`command not found` ではなく mise のエラーになっている。mise がインストールした `node` はあるが、このディレクトリではどのバージョンを使うかが決まっていない、という意味である。

## プロジェクトの外で使うバージョンを決める

エラーが勧めているとおり、`mise use` に `-g`（`--global`）を付けると、プロジェクトの外で使うバージョンを決められる。

```console
$ mise use -g node@lts
mise by @jdx – installing 1 tool
mise node@26.13.1 v26.13.1
mise node@26.13.1 11.20.0
mise ✓ node@26.13.1  1.9s  node-v26.13.1-linux-x64.tar.gz
mise ████████████████ 1/1 · installed 1 tool in 1.9s
mise ~/.config/mise/config.toml tools: node@26.13.1
$ cat ~/.config/mise/config.toml
[tools]
node = "lts"
```

書き込まれた先はホームディレクトリの `~/.config/mise/config.toml` である。これがグローバル設定で、どのディレクトリでも読み込まれる。プロジェクトの `mise.toml` に同じツールの指定があれば、プロジェクトのほうが使われる。

```console
$ node --version
v26.13.1
$ cd ~/src/hello
$ node --version
v24.22.3
```

プロジェクトの外では LTS の 26 が、`~/src/hello` の中では 24 が動く。

## 組み込まれたことを確かめる

```console
$ mise doctor | head -4
version: 2026.11.14 linux-x64 (2026-11-24)
activated: yes
shims_on_path: yes
self_update_available: yes
```

`activated: yes` になっていれば、組み込みは働いている。`no` のままなら、足した一行がそのシェルの読む設定ファイルに書かれているかを確かめる。

シェルに組み込む方法のほかに、shim という仕組みもある。エディターや IDE のように、シェルの設定を読まないプログラムから mise のツールを使うときに必要になる。仕組みと使い分けは、第 2 部の[「シェルとの統合」](../shell/README.md)の章で説明する。
