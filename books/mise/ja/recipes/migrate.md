# `asdf` や `nvm` から移る

バージョン管理ツールを乗り換えるのは、気が重い。プロジェクトごとに設定ファイルがあり、チームの全員が同じ日に移れるわけでもない。mise は既存のファイルをそのまま読めるので、一つのプロジェクトから、少しずつ移れる。

## 移る前に確かめる

シェルの設定を変える前に、既存のプロジェクトで、mise がどう動くかを見る。`.tool-versions` のあるプロジェクトで、次を実行する。

```console
$ mise config ls
~/.config/mise/config.toml   node
~/src/legacy/.tool-versions  node, jq
$ mise ls --current
jq    1.8.2    ~/src/legacy/.tool-versions  1.8.2
node  22.23.5  ~/src/legacy/.tool-versions  22.23.5
```

`.tool-versions` が読まれ、バージョンが認識されている。足りないツールを `mise install` で入れ、`mise exec -- node --version` で動くことを確かめる。

**mise は、asdf や nvm がインストールしたツールを使い回さない。** 自分の置き場所（`~/.local/share/mise/installs`）に、同じバージョンをインストールし直す。ディスクは余分に使うが、二つのツールが同じディレクトリを書き換えて壊す、ということが起こらない。

## シェルの設定を切り替える

プロジェクトが mise で動くことを確かめたら、シェルの設定から、古いツールの行を消して、mise の行を足す。

- asdf: `asdf.sh` を読み込む行と、asdf の shim のディレクトリを `PATH` に足す行を消す。
- nvm: `nvm.sh` を読み込む行を消す。
- pyenv、rbenv: `eval "$(pyenv init -)"` のような行を消す。

そして、`eval "$(mise activate bash)"` を足す（[「`mise activate`: シェルに組み込む」](../basics/activate.md)）。新しいシェルを開き、`mise doctor` と `command -v node` で、mise のツールが使われていることを確かめる。

古いツールと mise を同時に組み込むと、どちらの `node` が動くかが、`PATH` の順番で決まることになる。切り替えるときは、片方だけにする。

## `.tool-versions` を `mise.toml` に変える

`.tool-versions` のままでも mise は動くが、環境変数とタスクは書けず、ロックファイルの対象にもならない。`mise generate config` で、`mise.toml` に変換できる。`--dry-run` で、先に結果を見られる。

```console
$ mise generate config --tool-versions .tool-versions --dry-run
mise would write to mise.toml
[tools]
jq = "1.8.2"
node = "22.23.5"

$ mise generate config --tool-versions .tool-versions
mise writing to mise.toml
```

asdf での名前 `nodejs` は `node` に直されている。チームに asdf を使う人が残っていなければ、`.tool-versions` を消す。

```console
$ rm .tool-versions && mise ls --current
jq    1.8.2    ~/src/legacy/mise.toml  1.8.2
node  22.23.5  ~/src/legacy/mise.toml  22.23.5
```

asdf を使う人が残っているあいだは、`.tool-versions` を残し、完全なバージョンだけを書く。mise から更新するときは、`mise use --path .tool-versions --pin node@24` のように、ファイルを指定して `--pin` を付ける。

## `.nvmrc` や `.python-version` を使い続ける

nvm や pyenv のバージョンファイルは、ツールごとに有効にすれば読まれる。

```console
$ mise settings add idiomatic_version_file_enable_tools node
```

ファイルを残したまま mise に移れるので、nvm を使い続ける人がいても困らない。詳しくは[「`.tool-versions` や `.nvmrc` を読む」](../tools/version-files.md)を参照してほしい。

## グローバルのバージョンを移す

asdf のグローバルのバージョンは、`~/.tool-versions` に書かれている。mise は、親ディレクトリの `.tool-versions` も読むので、ホームディレクトリの下のプロジェクトでは、このファイルが効き続ける。

mise のグローバル設定に移すには、使いたいバージョンを `mise use -g` で一つずつ設定する。

```console
$ mise use -g node@24 python@3.14
```

動くことを確かめてから、`~/.tool-versions` を消す。

## コマンドの対応

| すること | asdf | mise |
|---|---|---|
| バージョンをインストールする | `asdf install nodejs 24.0.0` | `mise install node@24.0.0` |
| プロジェクトのバージョンを決める | `asdf set nodejs 24.0.0` | `mise use node@24.0.0`（インストールも行う） |
| 自分の既定のバージョンを決める | `asdf set -u nodejs 24.0.0` | `mise use -g node@24.0.0` |
| プラグインを足す | `asdf plugin add nodejs` | レジストリにあるツールには不要 |
| インストール済みを一覧する | `asdf list nodejs` | `mise ls node` |
| インストールできるものを一覧する | `asdf list all nodejs` | `mise ls-remote node` |
| いま有効なバージョンを見る | `asdf current` | `mise ls --current` |
| コマンドの実体を調べる | `asdf which node` | `mise which node` |
| アンインストールする | `asdf uninstall nodejs 24.0.0` | `mise uninstall node@24.0.0` |

nvm の `nvm install 24` と `nvm use 24` にあたるのは、`mise install node@24` と `mise shell node@24` である。プロジェクトのバージョンは `.nvmrc` を読ませるか、`mise use node@24` で `mise.toml` に書く。

**`mise set` は、asdf の `asdf set` とは別のものである。** `mise set` は環境変数を設定する。ツールのバージョンを決めるのは `mise use` である。

## 動きが違うところ

- asdf はコマンドを呼ぶたびに、shim がバージョンを決める。mise は、アクティベーションしたシェルでは、プロンプトの時点で `PATH` を書き換え、コマンドは実体を直接実行する。mise にも shim はあるが、シェルの設定を読まないプログラムのためのものである。
- asdf では、ツールごとにプラグインを足す必要がある。プラグインはシェルスクリプトで、インストールのたびに手元で実行される。mise はレジストリにあるツールを、プラグインなしで、組み込みのバックエンドから入れる。asdf のプラグインも `asdf:` バックエンドとして使える。
- nvm が入れるのは Node.js だけである。mise に移ると、Python や、`jq` のようなコマンドラインツールも、同じ `mise.toml` で管理できる。
