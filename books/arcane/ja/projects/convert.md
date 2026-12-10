# `docker run` を Compose に変換する

README に `docker run -d --name wiki -p 8100:80 ...` と書いてあるサービスを、Arcane で管理したい。Arcane は `docker run` のコマンドを貼り付けると、`compose.yaml` に変換してくれる。

## コマンドを貼り付けて変換する

新しいプロジェクトの画面で、右上の「Create Project」の右にある `▼` を押し、「Convert from Docker Run」を選ぶ。入力の欄に、`docker run` のコマンドを貼り付ける。

![Docker Run to Compose Converter のダイアログ。入力の欄にコマンドを貼り付けたところ](../images/screen-convert-dialog.png)

「Convert to Compose」を押すと、ダイアログが閉じ、新しいプロジェクトの画面に `compose.yaml` が読み込まれる。サービスの名前（ここでは `wiki`）がプロジェクトの名前になる。`-e` で渡した環境変数は `.env` にも書き出される。

![変換した compose.yaml が読み込まれた新しいプロジェクトの画面](../images/screen-convert-result.png)

`-p`、`-v`、`-e`、`--restart`、`--name` は、それぞれ対応する項目に変換された。`--cpus` と `--memory` は `deploy.resources.limits` に入った。変換は画面から呼ぶものと同じ API でも行えるが、API からの変換は動かして確かめていない。

## 名前付きボリュームは `external` になる

変換の結果で、気をつけたい点が 2 つある。1 つ目はボリュームである。`-v wiki_data:/data` の名前付きボリュームは `compose.yaml` の末尾で `external: true` と宣言された。`external` のボリュームは、Compose が作らず、すでにあるものを使う。ボリュームがない状態では、画面の「Up」でも、CLI の `projects up` でも、次のように失敗する。

```console
$ arcane-cli projects up wiki --agent 0

  Error
  failed to start project: failed to deploy project: external volume "wiki_data" not found
```

もともと `docker run` で使っていたボリュームを、そのまま引き継ぎたいときは、この動作が都合がよい。新しく作ってよいときは、先に `docker volume create wiki_data` でボリュームを作る。`external: true` の行を消す方法は動かして確かめていない。消すと、Compose がプロジェクト名の付いた別の名前のボリュームを作るはずで、`docker run` で使っていた `wiki_data` は引き継がれない。

```console
$ docker volume create wiki_data
wiki_data
$ arcane-cli projects up wiki --agent 0
 Network wiki_default Creating
 Network wiki_default Created
 Container wiki Creating
 Container wiki Created
 Container wiki Starting
 Container wiki Started
 Container wiki Waiting
 Container wiki Healthy

  ✓ Project wiki started successfully
```

2 つ目は結果の `compose.yaml` を「Create Project」を押す前に読み直しておくことである。たとえば `--health-cmd "curl -f localhost"` は `healthcheck` の `test: curl -f localhost` という文字列で書かれた。
