# `mise use`: ツールを入れて設定に書く

新しいプロジェクトを始めるとき、最初に決めるのは言語のバージョンである。mise では決めたバージョンをインストールすることと、それを設定ファイルに書き残すことを、`mise use` が一度に行う。

## 設定に書かずに一度だけ使う

設定を書く前に、mise がツールを入れて動かすところだけを見ておく。`mise exec` は、指定したバージョンのツールを `PATH` に置いて、`--` のあとのコマンドを実行する。

```console
$ mise exec node@24 -- node --version
mise by @jdx – installing 1 tool
mise node@24.22.3 v24.22.3
mise node@24.22.3 11.19.1
mise ✓ node@24.22.3  1.8s  node-v24.22.3-linux-x64.tar.gz
mise ████████████████ 1/1 · installed 1 tool in 1.8s
v24.22.3
```

Node.js 24 が入っていなかったので、mise はまずインストールし、それから `node --version` を実行した。最後の行がコマンドの出力である。この操作は設定ファイルを作らず、いまのシェルの環境も変えない。

## プロジェクトにツールを足す

プロジェクトのディレクトリを作り、そこで `mise use` を実行する。

```console
$ mkdir -p ~/src/hello && cd ~/src/hello
$ mise use node@24
mise by @jdx – installing 1 tool
mise ⇢ node@24.22.3  3ms · already installed
mise ████████████████ 1/1 · installed 0 tools · 1 already installed in 3ms
mise ~/src/hello/mise.toml tools: node@24.22.3
```

さきほど入れた 24.22.3 があるので、インストールは省かれた。最後の行が `mise.toml` に書いたことを知らせている。

```console
$ cat mise.toml
[tools]
node = "24"
```

書かれたのは `24.22.3` ではなく `24` である。これは「24 で始まるバージョンのどれか」という指定で、実際にどのバージョンを使うかは、その時点で mise が決める。指定の書き方と、同じバージョンに固定する方法は、[「バージョンの指定」](../tools/versions.md)と[「`mise.lock`: 解決したバージョンを固定する」](../tools/lock.md)で説明する。

設定を書いたので、`mise exec` にバージョンを渡さなくてもよくなる。

```console
$ mise exec -- node --version
v24.22.3
```

**`mise use` は、実行したシェルの `PATH` を変えない。** この時点で `node --version` とだけ打っても、`node` は見つからない。シェルに組み込むまでは、`mise exec --` を前に付けて実行する。組み込みはこの章の最後の[「`mise activate`: シェルに組み込む」](activate.md)で行う。

## いま有効なツールを確かめる

`mise ls --current` は、いまのディレクトリで有効なツールを一覧する。

```console
$ mise ls --current
node  24.22.3  ~/src/hello/mise.toml  24
```

列は左から、ツールの名前、実際に使われるバージョン、その指定が書かれているファイル、書かれている指定である。期待と違うバージョンが使われているときは、三列目を見れば、どのファイルが効いているかが分かる。

## 名前だけでツールを足す

言語処理系のほかに、コマンドラインのツールも同じように足せる。バージョンを付けなければ、`latest` という指定が書かれる。

```console
$ mise use ripgrep
mise by @jdx – installing 1 tool
mise ✓ ripgrep@16.0.0  600ms  ripgrep-16.0.0-x86_64-unknown-linux-gnu.tar.gz
mise ████████████████ 1/1 · installed 1 tool in 601ms
mise ~/src/hello/mise.toml tools: ripgrep@16.0.0
$ cat mise.toml
[tools]
node = "24"
ripgrep = "latest"
$ mise exec -- rg --version | head -1
ripgrep 16.0.0 (rev 669cb4c755)
```

ツールの名前は `ripgrep` で、コマンドの名前は `rg` である。mise は、ツールが提供する実行ファイルをそのまま `PATH` に置く。どんな名前で入れられるかは、`mise search <語>` や `mise registry` で調べられる。

## ツールが置かれる場所

インストールしたツールは、プロジェクトの中ではなく、`~/.local/share/mise/installs/<ツール>/<バージョン>` に置かれる。同じバージョンを使うプロジェクトがいくつあっても、実体は一つである。プロジェクトに置かれるのは `mise.toml` だけなので、これを Git にコミットすれば、クローンした人は `mise install` で同じツールをそろえられる。
