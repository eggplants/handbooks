# 最初のプロジェクトを動かす

ホストに SSH でつないで `docker compose up -d` と打つ作業を、画面の操作に置き換える。Arcane は 1 つの `compose.yaml` で定義したコンテナの組を「プロジェクト」と呼び、作成、起動、停止、削除をブラウザーから行う。nginx を 1 つ動かすだけの小さなプロジェクトで、作ってから消すまでを通して試す。

## プロジェクトを作る

サイドバーの Projects を開く。プロジェクトを作る前は、一覧は空である。

![プロジェクトがまだ 1 つもない Projects の画面](../images/screen-projects-empty.png)

右上の「Create Project」を押すと、エディターの画面に変わる。`compose.yaml` には nginx を 1 つ動かす例が最初から入っている。パンくずの「docker01 /」の右にある名前の欄に `web` と入力する。欄には、まだ名前がないあいだ `My New Project` と薄く出ている。

![名前の欄に web と入力した、新しいプロジェクトの画面](../images/screen-project-new.png)

この例はコンテナの名前を `nginx_service`、ボリュームの名前を `nginx_data` とし、ポートの指定に `"${NGINX_HOST_PORT:-8080}:80"` と書いている。環境変数 `NGINX_HOST_PORT` を決めていなければ、ホストの `8080` 番を使う書き方である。変数の渡し方は[「環境変数と変数ファイル」](../projects/variables.md)で説明する。

エディターの右上の「Create Project」を押すと、プロジェクトの詳細画面に移る。この時点ではファイルを保存しただけで、コンテナはまだ動いていない。状態は「Stopped」である。

![作成した直後の web の画面。状態は Stopped で、Up のボタンがある](../images/screen-project-created.png)

名前には英数字、`-`、`_` を使う。ほかの文字は `_` に置き換えられ、大文字は小文字になる。たとえば `My Web App` と入力すると、プロジェクトの名前は `my_web_app` になり、ファイルを置くディレクトリは `My_Web_App` になる。名前が Compose のプロジェクト名にそのまま使われるので、コンテナやボリュームの名前の先頭にもこの名前が付く。

## 「Up」で起動する

右上の「Up」を押す。`docker compose up -d` と同じ操作で、イメージがなければ取得し、コンテナを作って起動する。完了すると、状態が「Running」に変わる。「Services」のタブにはサービスの名前（`nginx`）と、`compose.yaml` に書いたポート（`8080` から `80/tcp`）が出る。

![起動した web の Services のタブ。状態は Running](../images/screen-project-running.png)

ホストで確かめる。

```console
$ docker ps --filter label=com.docker.compose.project=web --format 'table {{.Names}}\t{{.Image}}\t{{.Status}}\t{{.Ports}}'
NAMES           IMAGE          STATUS         PORTS
nginx_service   nginx:alpine   Up 6 seconds   0.0.0.0:8080->80/tcp, [::]:8080->80/tcp
$ curl -sI localhost:8080 | head -n 1
HTTP/1.1 200 OK
```

Arcane が起動したものは、ふつうの Docker Compose のプロジェクトである。ホストの `docker compose` コマンドからも見える。

```console
$ docker compose ls --filter name=web
NAME                STATUS              CONFIG FILES
web                 running(1)          /home/alice/arcane/projects/web/compose.yaml
```

ホストの `docker compose` で操作すると、画面から起動したのと同じコンテナが対象になる。Arcane は、コンテナに付いた Compose のラベルを手がかりに状態を調べているからである。

## プロジェクトのファイルの置き場所

作ったプロジェクトのファイルは、`ARCANE_PROJECTS_DIRECTORY` に決めたディレクトリの下に、プロジェクトごとのディレクトリとして置かれる。

```console
$ ls -l ~/arcane/projects/web
total 4
-rw-r--r--    1 alice    alice          250 Dec 10 01:27 compose.yaml
```

ファイルの持ち主は `PUID` に決めたユーザーである。編集は画面のエディターでも、ホストのエディターでもできる。編集のしかたは[「ファイルを編集して反映する」](../projects/edit.md)で説明する。

## 止める、消す

詳細画面の「Down」を押すと、コンテナを止めて消す。`docker compose down` と同じ操作である。ボリュームは消えない。

```console
$ docker ps -a --filter label=com.docker.compose.project=web --format '{{.Names}}'
$ docker volume ls --filter name=web_nginx --format '{{.Name}}'
web_nginx_data
```

コンテナは消えたが、ボリューム `web_nginx_data` は残っている。「Up」を押すと、同じボリュームを使って、コンテナを作り直せる。

プロジェクトごと消すには、「アクション」のメニューの「Destroy」を使う。確認のダイアログには「Remove volumes (Warning: Data will be lost)」のチェックボックスがある。既定ではチェックが入っていない。チェックを入れないまま「Destroy」を押すと、コンテナとプロジェクトのファイルが消え、ボリュームは残る。

```console
$ ls ~/arcane/projects/web
ls: /home/alice/arcane/projects/web: No such file or directory
$ docker volume ls --filter name=web_nginx --format '{{.Name}}'
web_nginx_data
```

ボリュームの中身を捨てたいときは、このチェックを入れる。チェックを入れると、ボリュームの中身も消え、元に戻せない。プロジェクトのファイルはチェックの有無にかかわらず消える。
