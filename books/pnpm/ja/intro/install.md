# `pnpm` の導入

pnpm の入れ方はいくつもあるが、どれで入れても、手元に置かれるのは同じ単一の実行ファイルである。ふだん使っているパッケージマネージャーがあればそれを使い、なければ公式のスクリプトを使えばよい。

## 公式のスクリプト

Linux と macOS では、次のスクリプトが最新の pnpm をダウンロードして入れる。Node.js は要らない。

```console
$ curl -fsSL https://get.pnpm.io/install.sh | sh -
```

Windows では PowerShell で次を実行する。

```powershell
Invoke-WebRequest https://get.pnpm.io/install.ps1 -UseBasicParsing | Invoke-Expression
```

スクリプトはダウンロードした pnpm に `pnpm setup` を実行させる。`pnpm setup` は pnpm を `PNPM_HOME`（Linux では `~/.local/share/pnpm`、macOS では `~/Library/pnpm`）に置き、シェルの設定ファイルに次のような行を書き足す。bash なら `~/.bashrc` である。

```sh
# pnpm
export PNPM_HOME='/home/alice/.local/share/pnpm'
case ":$PATH:" in
  ":$PNPM_HOME/bin:"*) ;;
  *) export PATH="$PNPM_HOME/bin:$PATH" ;;
esac
# pnpm end
```

新しい端末を開くか、書き足されたファイルを `source` すると、`pnpm` が使えるようになる。シェルの設定ファイルを書き換えたくなければ、`PNPM_NO_MODIFY_PATH=1` を付けて実行する。そのときは、足すべき行を表示するだけで、ファイルには書かない。

```console
$ curl -fsSL https://get.pnpm.io/install.sh | env PNPM_NO_MODIFY_PATH=1 sh -
```

決まったバージョンを入れるには、`PNPM_VERSION` にバージョンを入れて実行する。

```console
$ curl -fsSL https://get.pnpm.io/install.sh | env PNPM_VERSION=12.23.0 sh -
```

## `npm`

Node.js が入っていれば、npm から入れられる。`npx get-pnpm` は、公式のスクリプトと同じく単一の実行ファイルを `PNPM_HOME` に置いて PATH を設定する。カレントディレクトリのプロジェクトが pnpm のバージョンを指定していれば、そのバージョンを入れる。

```console
$ npx get-pnpm
```

`npm install -g` で、npm のグローバルパッケージとして入れることもできる。

```console
$ npm install -g pnpm@latest
```

## Homebrew

```console
$ brew install pnpm
```

Homebrew で入れた pnpm は Homebrew で更新する（`brew upgrade pnpm`）。`pnpm self-update` は Homebrew が入れた pnpm を書き換えない。

## `mise`

```console
$ mise use -g pnpm
```

## Scoop

```console
$ scoop install pnpm
```

## リリースページから入れる

GitHub のリリースページ（<https://github.com/pnpm/pnpm/releases>）には、OS と CPU ごとのアーカイブがある。Linux の x64 なら `pnpm-linux-x64.tar.gz` である。展開した `pnpm` をそのまま実行してもよいし、`pnpm setup` を実行して `PNPM_HOME` に入れてもよい。次の例では `~/Downloads` で展開した。

```console
$ tar xzf pnpm-linux-x64.tar.gz
$ ./pnpm setup
Installing pnpm CLI globally from /home/alice/Downloads
.../global/v11/1ca1d-18ed79a08f88b800-0  | Progress: resolved 1, reused 0, downloaded 0, added 0
Packages are hard linked from the content-addressable store to the virtual store.
  Content-addressable store is at: /home/alice/.local/share/pnpm/store/v11
  Virtual store is at:             ../.local/share/pnpm/store/v11/links
.../global/v11/1ca1d-18ed79a08f88b800-0  | Progress: resolved 1, reused 0, downloaded 0, added 1, done

dependencies:
+ pnpm file:../../../../../../Downloads

Done in 26ms using pnpm v12.23.0
Appended new lines to /home/alice/.bashrc

The following configuration changes were made:
export PNPM_HOME='/home/alice/.local/share/pnpm'
case ":$PATH:" in
  ":$PNPM_HOME/bin:"*) ;;
  *) export PATH="$PNPM_HOME/bin:$PATH" ;;
esac

To start using pnpm, run:
source /home/alice/.bashrc
```

`pnpm setup` は、`PNPM_HOME/bin` に `pnpm` のほか、短い別名の `pn`、`pnpx`、`pnx` を置く。

## 入ったことを確かめる

```console
$ pnpm --version
12.23.0
```

ほかの方法で入れた古い pnpm が PATH の先にあると、新しく入れた pnpm ではなくそちらが動く。`--version` が思ったバージョンでなければ、`which pnpm`（Windows では `where.exe pnpm.*`）で、どの `pnpm` が動いているかを確かめる。

## `pnpm` を更新する

`pnpm self-update` は pnpm を `latest` タグのバージョンに更新する。バージョンを渡せば、そのバージョンにする。

```console
$ pnpm self-update
$ pnpm self-update 12.25.1
```

pnpm のバージョンを固定したプロジェクトの中で実行すると、`self-update` はグローバルの pnpm を入れ替えるほかに、プロジェクトの `package.json` に書いたバージョンも書き換える（[「`devEngines.packageManager`: `pnpm` のバージョンを固定する」](../versions/package-manager.md)）。

## シェルの補完

`pnpm completion <シェル>` は補完のスクリプトを標準出力に書く。対応しているシェルは `bash`、`zsh`、`fish`、`pwsh` である。

```console
$ pnpm completion zsh > ~/.pnpm-completion.zsh
$ echo 'source ~/.pnpm-completion.zsh' >> ~/.zshrc
```

補完はサブコマンドとオプションのほか、`pnpm run` のあとでは `package.json` のスクリプト名も候補に出す。短い別名の `pn` も補完される。
