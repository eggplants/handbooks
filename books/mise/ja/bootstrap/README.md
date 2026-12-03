# bootstrap

新しいマシンを使える状態にするまでに、何をするだろうか。パッケージマネージャーでいくつかのコマンドを入れ、dotfiles のリポジトリをクローンし、シェルの設定に数行を足し、言語処理系を入れる。手順はだいたい頭に入っているが、毎回どこかを忘れ、数週間たってから「あのコマンドが入っていない」と気づく。

`mise bootstrap` は、この手順を宣言に変える。グローバル設定の `[bootstrap]` に、マシンがどうなっていてほしいかを書いておき、`mise bootstrap` を実行すると、mise が、いまのマシンと宣言を比べて、足りないところだけを埋める。

## 宣言できるもの

| セクション | 宣言するもの |
|---|---|
| `[bootstrap.packages]` | apt、dnf、pacman、Homebrew、WinGet などで入れる、OS のパッケージ |
| `[bootstrap.repos]` | クローンしておく Git リポジトリ |
| `[dotfiles]` | 追跡、配置、部分的な編集（前の章） |
| `[bootstrap.mise_shell_activate]` | シェルの設定ファイルへの、`mise activate` の書き込み |
| `[bootstrap.user]` | ログインシェル |
| `[bootstrap.services]` | ユーザーのサービス |
| `[tools]` | mise が入れるツール |
| `[bootstrap.hooks]` | 決まった時点で実行するコマンド |
| `[tasks.bootstrap]` | 上のどれにも当てはまらない、残りの手順 |

このほかに、ユーザーとグループ、システムのファイル、ファイアウォール、Docker Compose のプロジェクト、macOS の設定（Dock や Finder など）、systemd のユニットや LaunchAgent も宣言できる。

`[tools]` と `[bootstrap.packages]` の違いは押さえておきたい。`[tools]` のツールは、mise が自分の置き場所にインストールし、プロジェクトごとにバージョンを切り替える。`[bootstrap.packages]` のパッケージは、OS のパッケージマネージャーがシステムに入れるもので、マシン全体で一つである。プロジェクトごとにバージョンを決めたいものは `[tools]` に、ライブラリや、マシンに一つあればよいコマンドは `[bootstrap.packages]` に書く。

## 実行される順番

`mise bootstrap` は、宣言を決まった順に適用する。主なものを並べると、次のようになる。

![mise bootstrap が、パッケージ、リポジトリ、dotfiles、シェル、ツール、タスクの順に適用する](../images/bootstrap-order.svg)

1. パッケージ（`packages`）
2. リポジトリ（`repos`）
3. dotfiles（`dotfiles`）
4. シェルの設定（`mise-shell-activate`）
5. ツール（`tools`）
6. `bootstrap` タスク（`task`）

この順番には意味がある。パッケージが先なので、Git をパッケージとして入れてから、リポジトリをクローンできる。リポジトリが dotfiles より先なので、クローンした dotfiles のリポジトリを原本にして、配置できる。ツールがタスクより先なので、`bootstrap` タスクの中で、インストールしたばかりのツールを使える。

括弧の中はそれぞれの部分の名前で、`--only` や `--skip` で、実行する部分を選ぶときに使う。

## 自動では動かない

**mise が `[bootstrap]` を自分から適用することはない。** `mise install` も、アクティベーションしたシェルも、`[bootstrap]` には触れない。動くのは、`mise bootstrap` か、`mise bootstrap packages apply` のような部分ごとのコマンドを、自分で実行したときだけである。パッケージのインストールは `sudo` を伴うことが多いので、`cd` しただけで実行されるようにはなっていない。

宣言のある部分はいまの状態と比べて、違うところだけを変える。そのため、設定を変えるたびに、何度実行してもよい。

この章は前の章の `laptop` を引き継ぐ。グローバル設定には、追跡の宣言が二つ書かれている。
