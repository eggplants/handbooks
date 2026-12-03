# シェルとの統合

`cd` しただけで `node` のバージョンが変わるのは、便利だが不思議でもある。シェルは `mise.toml` のことを知らない。誰かが、ディレクトリを移ったことに気づいて `PATH` を書き換えているはずである。

mise がこれを実現する方法は二つある。プロンプトのたびに環境を書き換えるアクティベーションと、コマンドが呼ばれた瞬間にバージョンを選ぶ shim である。

![アクティベーションはシェルの PATH を書き換え、shim は呼ばれるたびに実体を選ぶ](../images/activate-vs-shims.svg)

## アクティベーションのしくみ

`eval "$(mise activate bash)"` の `mise activate bash` はシェルに読み込ませるスクリプトを出力する。このスクリプトは二つのことをする。

一つめはプロンプトを表示する直前と、ディレクトリを移った直後に、`mise hook-env` を呼ぶようにすることである。bash では `PROMPT_COMMAND` と、`cd` を包む関数を使う。`mise hook-env` は、いまのディレクトリの設定を読み、前回から変わっていれば、`PATH` や環境変数を書き換える `export` と `unset` の列を出力する。シェルはそれを `eval` する。

二つめは `mise` という名前のシェル関数を定義することである。`mise shell` と `mise deactivate` は、いまのシェルの環境変数を書き換える必要がある。子プロセスである `mise` コマンドにはそれができないので、この二つだけは関数が出力を受け取って `eval` する。それ以外のサブコマンドは、関数がそのまま `mise` コマンドに渡す。

結果として、プロジェクトの中では、`PATH` の先頭にツールの実体のディレクトリが並ぶ。

```console
$ cd ~/src/hello
$ echo $PATH | tr ':' '\n' | head -4
/home/alice/.local/share/mise/installs/node/24/bin
/home/alice/.local/share/mise/installs/ripgrep/latest/.mise-bins
/home/alice/.local/share/mise/shims
/home/alice/.local/bin
```

`node` と打つと、シェルは一行目のディレクトリにある実体を直接実行する。mise は間に入らない。

三行目の `shims` は次のページで説明する shim の置き場所である。アクティベーションは、既定ではこのディレクトリもツールの実体より後ろに足す。プロジェクトの外で `node` と打ったときに、`command not found` ではなく mise のエラーが出たのは、この shim が呼ばれたためである。

## アクティベーションが効かない場面

アクティベーションは、シェルがプロンプトを表示することを前提にしている。次のような場面では、`mise hook-env` が呼ばれないので、環境が切り替わらない。

- シェルスクリプトの中。対話的でないシェルは `~/.bashrc` を読まず、プロンプトも表示しない。
- エディターや IDE が起動するプログラム。エディターは起動したときの環境を持ち続け、開いたプロジェクトに合わせて `PATH` を変えたりはしない。
- CI や `cron`。

こうした場面には `mise exec` か shim を使う。

| 方法 | 環境が決まるとき | 向いている場面 |
|---|---|---|
| `mise activate` | プロンプトの表示と `cd` のたび | 自分が入力する対話的なシェル |
| shim | shim のコマンドが呼ばれるたび | エディター、IDE、GUI のアプリケーション |
| `mise exec` / `mise run` | そのコマンドの実行時 | スクリプト、CI |

## アクティベーションをやめる

`mise deactivate` は、いまのシェルでアクティベーションを解除し、mise が足した `PATH` と環境変数を元に戻す。新しいシェルではまた有効になるので、やめるときは `~/.bashrc` から `mise activate` の行を消す。
