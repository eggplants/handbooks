# 環境変数と変数ファイル

最初のプロジェクトの `compose.yaml` には、`"${NGINX_HOST_PORT:-8080}:80"` という行があった。`NGINX_HOST_PORT` を決めていなければ `8080` を使う、という書き方である。最初のプロジェクト `web`（コンテナ名は `nginx_service`）を作り直した状態から始める。この値を、ファイルを書き換えずに変えたい。Arcane には、値の置き場所が 2 つある。プロジェクトごとの `.env` と、すべてのプロジェクトで共有する「グローバル変数」である。

## プロジェクトの `.env` で決める

プロジェクトのディレクトリに `.env` を置くと、Compose の標準の仕組みで、`compose.yaml` の `${...}` に値が入る。画面でも、プロジェクトの「Configuration」のタブで、ファイルの一覧に `.env` が出て、編集できる。

```console
$ docker port nginx_service
80/tcp -> 0.0.0.0:8080
80/tcp -> [::]:8080
$ cd ~/arcane/projects/web
$ printf 'NGINX_HOST_PORT=8090\n' > .env
$ ls -a
.
..
.env
compose.yaml
$ docker port nginx_service
80/tcp -> 0.0.0.0:8090
80/tcp -> [::]:8090
```

`.env` を作ったあと、画面で「Redeploy」を押してから、`docker port` でポートを見る。`.env` を置いただけでは、動いているコンテナは変わらない。「Redeploy」を押すと、値が変わったサービスだけが作り直され、ポートが `8090` になった。

## グローバル変数で決める

複数のプロジェクトで同じ値を使うときは、サイドバーの Projects の下にある Variables で決める。「変数の作成」のシートでは次の項目を入力する。

| 項目 | 内容 |
|---|---|
| キー、値 | 変数の名前と値。「.env を貼り付ける」のタブでは、複数の変数をまとめて登録できる |
| 秘密 | 有効にすると、値を暗号化して保存し、保存後は画面に表示しない |
| すべてのコンテナに注入する | 有効にすると、この変数をすべてのコンテナの環境変数に加える。無効のときは、Compose ファイルの `${...}` の置き換えにだけ使う |
| Scope | 「すべてのエージェント」は、あとから追加するホストにも適用する。「特定の薬剤」（表示のまま。実際は特定のエージェント）では、選んだホストにだけ適用する |

![変数の作成のシート。キーと値を入力し、秘密、注入、Scope を選ぶ](../images/screen-variable-create.png)

`NGINX_HOST_PORT` を値 `8085` のグローバル変数として登録する。注入のスイッチは無効のまま登録した。次の例では、変数を登録する前にプロジェクトの `.env` を消し、登録したあとで「Redeploy」を押している。

```console
$ docker port nginx_service
80/tcp -> 0.0.0.0:8085
80/tcp -> [::]:8085
```

プロジェクトの `.env` がない状態では、グローバル変数の `8085` が使われた。グローバル変数はプロジェクトの置き場所にある `.env.global` というファイルに書き出される。`arcane:noinject` のコメントはこの変数をコンテナに注入しない、という印である。

```console
$ cat ~/arcane/projects/.env.global
# Global Environment Variables
# These variables are available to all projects
# arcane:noinject NGINX_HOST_PORT

NGINX_HOST_PORT=8085
```

## どの値が使われるか

同じ名前の値が複数の場所にあるときは、プロジェクトに近いものが使われる。グローバル変数が `8085` のまま、プロジェクトの `.env` にも `8090` を決めると、ポートは `8090` になる。

```console
$ printf 'NGINX_HOST_PORT=8090\n' > ~/arcane/projects/web/.env
$ docker port nginx_service
80/tcp -> 0.0.0.0:8090
80/tcp -> [::]:8090
```

![compose.yaml の ${NGINX_HOST_PORT:-8080} に入る値は、プロジェクトの .env、グローバル変数、compose.yaml の既定値の順に探して、最初に見つかったものになる](../images/variables-precedence.svg)

## コンテナの環境変数に渡すとき

`.env` とグローバル変数は `compose.yaml` の中の `${...}` を置き換えるだけで、コンテナの中の環境変数にはならない。

```console
$ docker exec nginx_service env | grep NGINX_HOST_PORT; true
```

何も出力されない。コンテナの環境変数にするには、`compose.yaml` の `environment` や `env_file` に書く、というふつうの Compose のやり方がある。それとは別に、Arcane には 2 つの方法がある。

- グローバル変数の「すべてのコンテナに注入する」を有効にする
- Settings の「Env変数を自動的に注入する」（`autoInjectEnv`）を有効にする。プロジェクトの `.env` の変数がそのプロジェクトのすべてのコンテナに渡される

1 つ目から試す。登録した `NGINX_HOST_PORT` の「すべてのコンテナに注入する」を有効にして、Redeploy する（画面の切り替えと同じ操作を、CLI の `variables update --inject` で行った）。

```console
$ docker exec nginx_service env | grep NGINX_HOST_PORT
NGINX_HOST_PORT=8085
```

2 つ目はプロジェクトの `.env` に `GREETING=hello` を書き、Settings の `autoInjectEnv` を有効にして Redeploy する。

```console
$ docker exec nginx_service env | grep GREETING
GREETING=hello
```

グローバル変数を注入した例では、プロジェクトの `.env` に `8090` があるのに、コンテナの環境変数には、グローバル変数の `8085` が入った。ポートの置き換えには、前の節のとおり `8090` が使われている。`${...}` の置き換えにはプロジェクトの `.env`、コンテナの環境変数にはグローバル変数が使われた。同じ名前を両方に決めると食い違うので、決めないでおく。

注入した変数はコンテナの中のプロセスから見えるようになる。パスワードのような秘密の値を、すべてのコンテナに渡すと、関係のないコンテナにも見えてしまう。注入は必要なものにだけ使う。
