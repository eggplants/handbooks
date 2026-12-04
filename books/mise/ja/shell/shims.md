# shim: エディターやスクリプトから使う

エディターの拡張機能が `node` を見つけられない、という経験はないだろうか。ターミナルでは動くのに、エディターから起動したリンターだけが「`node` がない」と言う。エディターはシェルの設定ファイルを読まないので、アクティベーションが足した `PATH` を知らないためである。

shim はこの場面のための仕組みである。

## shim の正体

mise はツールをインストールするたびに、そのツールが提供するコマンドと同じ名前のファイルを `~/.local/share/mise/shims` に作る。

```console
$ ls ~/.local/share/mise/shims
corepack
jq
just
node
npm
npx
prettier
rg
$ readlink ~/.local/share/mise/shims/node
/home/alice/.local/bin/mise
```

どの shim も `mise` の実行ファイルへのシンボリックリンクである。`node` という名前で呼ばれた `mise` はいまのディレクトリの設定を読んで使うバージョンを決め、`[env]` の変数を設定してから、本物の `node` を実行する。

shim はコマンドごとに一つで、バージョンごとには作られない。どのバージョンを動かすかは、呼ばれるたびに決まる。

## shim のディレクトリを `PATH` に置く

shim を使うには、このディレクトリを `PATH` の前のほうに置く。`mise activate` に `--shims` を付けると、そのための一行が出力される。

```console
$ mise activate bash --shims
export PATH="/home/alice/.local/share/mise/shims:$PATH"
```

これを `PATH` に足した状態で、ディレクトリを移りながら `node` を呼ぶ。アクティベーションはしていない。

```console
$ cd ~/src/hello && node --version
v24.22.3
$ cd ~/src/api && node --version
v22.23.5
$ cd ~ && node --version
v26.13.1
```

プロンプトのフックがなくても、呼ばれた場所の設定に合うバージョンが動いている。

## どこに書くか

エディターや GUI のアプリケーションは、多くの場合、ログインシェルの設定（`~/.bash_profile`、`~/.zprofile`）から環境を受け継ぐ。そこで、ログインシェルの設定に shim を、対話的なシェルの設定にアクティベーションを書く、という組み合わせがよく使われる。

```sh
# ~/.bash_profile に書く
eval "$(mise activate bash --shims)"
```

```sh
# ~/.bashrc に書く
eval "$(mise activate bash)"
```

zsh なら、`~/.zprofile` と `~/.zshrc` に同じように書く。[「`mise bootstrap`: 宣言して適用する」](../bootstrap/apply.md)で扱う `[bootstrap.mise_shell_activate]` は、この二つを代わりに書いてくれる。

ログインシェルの設定を変えたあとは、エディターを再起動する。デスクトップ環境によっては、ログインし直す必要がある。

## shim とアクティベーションの違い

shim は、アクティベーションの代わりをすべて務められるわけではない。

**shim はシェル自身の環境変数を変えない。** `[env]` の変数は、shim が起動したプログラムには渡るが、シェルで `echo` しても見えない。

```console
$ cd ~/src/hello
$ echo "NODE_ENV=[$NODE_ENV]"
NODE_ENV=[]
$ node -p process.env.NODE_ENV
development
```

**`which` は shim のパスを返す。** 実体の場所を知りたいときは `mise which` を使う。

```console
$ which node
/home/alice/.local/share/mise/shims/node
$ mise which node
/home/alice/.local/share/mise/installs/node/24/bin/node
```

また、shim は呼ばれるたびに、mise が設定を読んでから実体を起動する。アクティベーションしたシェルでは、実体が直接起動される。対話的なシェルではアクティベーションを使い、shim はシェルの設定を読まないプログラムのために置く、と分けるのがよい。

## shim を作り直す

shim は、ツールのインストールとアンインストールのたびに mise が更新する。`npm install -g` で入れたコマンドのように、mise を通さずに増えた実行ファイルには shim がない。そのときは `mise reshim` を実行すると、インストール済みのツールが持つ実行ファイルに合わせて、shim が作り直される。
