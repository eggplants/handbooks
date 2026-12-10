# テンプレートから始める

新しいサービスを試すたびに、`compose.yaml` をゼロから書くのは手間がかかる。かといって、どこかの README の例をコピーすると、環境変数の一覧も別に探すことになる。Arcane の「テンプレート」は `compose.yaml` と `.env` を 1 組にして名前を付けたもので、新しいプロジェクトの出発点になる。

## ローカルのテンプレートを作る

自分のチームで繰り返し使う構成は、ローカルのテンプレートにしておく。Projects の下の Templates で「Create Template」を押すか、CLI の `arcane-cli templates create` を使う。次の例は `tpl.yaml` と `tpl.env` を用意して登録する（`cat` の出力の最後の 1 行が `tpl.env` である）。

```console
$ cat tpl.yaml tpl.env
services:
  web:
    image: nginx:alpine
    ports:
      - "${WEB_PORT:-8080}:80"
WEB_PORT=8080
$ arcane-cli templates create --name "Web Basic" --description "A tiny nginx site" --file tpl.yaml --env-file tpl.env

  ✓ Template created successfully
  ID                 28e8264a-7275-4fef-800f-55724573aaf3
  Name               Web Basic
```

ローカルのテンプレートはホストのディレクトリではなく、Arcane のデータベースに入る。マネージャーのデータのディレクトリにある `templates/` には、`.compose.template` と `.env.template` だけがある。この 2 つのファイルは新しいプロジェクトの画面に最初から入っている nginx の例で、Templates の右上の「Edit Default」から書き換えられる。

## レジストリを足す

テンプレートはレジストリから取り込むこともできる。レジストリはテンプレートの一覧を書いた `registry.json` の URL である。最初は、レジストリが 1 つも登録されていない。Templates の「Manage Registries」のタブで「Add Registry」を押し、URL を入れる。公式のドキュメントはコミュニティのレジストリとして `https://registry.getarcane.app/registry.json` を案内している。

![Manage Registries のタブ。Community のレジストリが有効で、URL と説明が出ている](../images/screen-registries.png)

登録すると、コミュニティのレジストリから 135 件のテンプレートが加わった（2026 年 12 月の時点）。レジストリごとに、スイッチで有効と無効を切り替えられ、「Remove」で登録を外せる。

`registry.json` を自分で作って配る形式は、公式のドキュメントの「Template Registries」にある。ただし、この形式で作ったレジストリを手元の別のコンテナから配って試したところ、Arcane は読み込まなかった。ログには、次の警告が出ていた。

```text
failed to fetch templates from registry registry="Acme Templates" url=http://template-registry/registry.json error="create request: Remote URL is not allowed: blocked IP address 172.19.0.3"
```

Arcane は、レジストリの URL がループバック、プライベートアドレス、リンクローカル、`100.64.0.0/10`（Tailscale が使う範囲）などに解決されると、取得を断る。この制限を外す設定は見つからなかった。`acme` のような社内のテンプレートのレジストリを、プライベートアドレスのホストで配ると、読み込めなかった。このため、自作のレジストリの動作はこの本では確かめていない。

## テンプレートでプロジェクトを作る

新しいプロジェクトの画面で、右上の「Create Project」の右にある `▼` を押し、「Use Template」を選ぶ。

![テンプレートを選ぶダイアログ。Community と Local のグループがあり、Local の Web Basic に Use Now のボタンがある](../images/screen-template-choose.png)

ダイアログでは、レジストリごとにテンプレートがまとまり、検索と並べ替えができる。「Use Now」を押すと、テンプレートの `compose.yaml` と `.env` が、新しいプロジェクトの画面に読み込まれる。プロジェクトの名前には、テンプレートの名前の空白が `-` に、大文字が小文字になって入る（`Web Basic` が `web-basic` になった）。作成後の名前は確かめていない。

![Web Basic を読み込んだ新しいプロジェクトの画面。名前は web-basic で、compose.yaml と .env がある](../images/screen-template-loaded.png)

この時点では、プロジェクトはまだ作られていない。内容を確かめて、必要なら直してから、「Create Project」を押す。コミュニティのテンプレートには、イメージのタグを `latest` にしているものがある。作る前に、`image` の行を確かめておくとよい。

レジストリのテンプレートには一覧のカードに「Download」のボタンもある。押すと、そのテンプレートがローカルにコピーされ、レジストリにつながらなくても使える。

CLI の `arcane-cli templates download <ID>` はレジストリのテンプレートをローカルに取り込み、`-o compose.yaml` を付けると、その `compose.yaml` をファイルにも書き出す（ソースで確かめた）。すでにローカルにあるテンプレートに実行すると、「Template is already local」で断られる（こちらは動かして確かめた）。
