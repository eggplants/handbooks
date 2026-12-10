# イメージを取得する、ビルドする

プロジェクトを動かすたびに、ホストにはイメージが溜まっていく。2 台のホストのうち、どちらにどのイメージがあるのか。いま使われているのはどれか。`ssh` で入って `docker images` を打たなくても、Arcane の Images の画面で分かる。

## 一覧で使用中かを確かめる

サイドバーの Images を開くと、全ホストのイメージが 1 つの表に並ぶ。

![Images の一覧。エージェントの列があり、docker01 と docker02 のイメージが並んでいる](../images/screen-images-list.png)

表の列のうち、Arcane に特有のものは次のとおりである。

- 「エージェント」: イメージがあるホスト。`nginx` が docker01 と docker02 の両方にあれば、行も 2 つに分かれる
- 「Status」: コンテナから参照されていれば「In Use」、なければ「Unused」
- 「Updates」: 更新があるかどうか。しくみは[「イメージの更新を検出して、反映する」](../updates/README.md)で説明する
- 「脆弱性」: 脆弱性のスキャンの結果。スキャンするまでは「スキャンされていない」と出る（[「脆弱性をスキャンする」](../ops/vulnerability.md)）

CLI ではホストの 1 つを `--agent` で選んで、JSON から必要な欄だけを取り出せる。

```console
$ arcane-cli images list --agent 0 --json | jq -r '.data[] | [.repo, .tag, .inUse] | @tsv'
<none>	<none>	false
<none>	<none>	false
<none>	<none>	false
<none>	<none>	false
<none>	<none>	false
<none>	<none>	false
alpine	3.19	false
alpine	3.20	false
alpine	latest	false
busybox	1.36	false
dexidp/dex	v2.45.1	true
ghcr.io/getarcaneapp/manager	v3.2.1	true
ghcr.io/getarcaneapp/tools	latest	false
ghcr.io/rustic-rs/rustic	v0.12.0	false
gitea/gitea	1-rootless	true
localhost:5000/acme/web	1	false
localhost:5000/acme/web	<none>	false
nginx	alpine	true
python	3-alpine	true
redis	alpine	true
```

CLI の一覧は 1 回に 20 件までなので、この出力は一部である（[「CLI で操作する」](../cli/README.md)）。

## イメージを取得する

右上の「Pull Image」を押すと、取得するホスト、イメージの名前、タグを入力するシートが開く。タグを空にしたときに `latest` になるかは、動かして確かめていない。

![Pull Image のシート。エージェント、イメージの名前、タグを入力する](../images/screen-pull-image.png)

CLI では `arcane-cli images pull` にイメージの参照を渡す。

```console
$ arcane-cli images pull alpine:3.19 --agent 0

  Pulling image: alpine:3.19
  3.19: Pulling from library/alpine
  Digest: sha256:6baf43584bcb78f2e5847d1de515f23499913ac9f12bdf834811a3145eb11ca1
  Status: Image is up to date for alpine:3.19

  ✓ Image pulled successfully
```

このイメージはすでにホストにあるので、`Image is up to date` と出て、何も取得されない。

## プライベートレジストリの資格情報を預ける

社内のレジストリ `localhost:5000` に、ユーザー名とパスワードが必要なイメージ `acme/web:1` がある。資格情報を渡さずに取得すると、Docker のコマンドも、Arcane も、同じ理由で断られる。

```console
$ docker pull localhost:5000/acme/web:1
Error response from daemon: failed to resolve reference "localhost:5000/acme/web:1": pull access denied, repository does not exist or may require authorization: authorization failed: no basic auth credentials
```

Arcane の `images pull` も同じ `no basic auth credentials` で失敗した。ホストで `docker login` を済ませても、結果は変わらなかった。Arcane は自分で預かった資格情報を使って取得する。サイドバーの Images の下の「レジストリ」で「Add Registry」を押す。

![Add Registry のシート。レジストリのタイプ、URL、ユーザー名、トークン、リポジトリ名などを入力する](../images/screen-registry-add.png)

| 項目 | 内容 |
|---|---|
| レジストリ・タイプ | 「ジェネリック（Docker / OCI）」か、AWS の ECR。ECR では、アクセスキーとリージョンを入力する。キーを空にすると、ホストの IAM ロールを使う |
| Registry URL | `ghcr.io` や `registry.example.com` のようなホスト名。空にするか `docker.io` で、Docker Hub になる |
| ユーザー名、トークン | パスワードか、アクセストークン |
| リポジトリ名 | 1 行に 1 つ。ビルドしたイメージをプッシュするときの選択肢になる |
| Allow Insecure Connection | HTTP のレジストリに接続する。この例は HTTP なので有効にした |

ECR、Docker Hub の指定、「Push」は、動かして確かめていない。

CLI でも登録でき、接続を試すこともできる。コマンドラインに書いたトークンは、シェルの履歴に残る。本物の資格情報は、画面から入力するほうがよい。

```console
$ arcane-cli registries create --url localhost:5000 --username alice --token 'Registry-pass-1' --insecure --description "team registry"

  ✓ Registry created successfully

  Registry Details
  ID                 d4795258-853a-4064-bfd7-125d0a55139b
  URL                localhost:5000
  Username           alice
  Type               generic
  Enabled            true
  Insecure           true
$ arcane-cli registries test $(arcane-cli registries list --json | jq -r '.data[0].id')

  ✓ Registry connection test successful
$ arcane-cli images pull localhost:5000/acme/web:1 --agent 0

  Pulling image: localhost:5000/acme/web:1
  1: Pulling from acme/web
  Digest: sha256:fce2b71d84902b403d4049ba71a7d04131a6f22e9d3229bca6bbd9e9bb367b3e
  Status: Downloaded newer image for localhost:5000/acme/web:1

  ✓ Image pulled successfully
```

登録すると、取得が通った。一覧にはそのレジストリから何回取得したかが「プルの使用」の列に出る。

![レジストリの一覧。localhost:5000 が有効で、取得に使われた回数が出ている](../images/screen-registries.png)

## ビルドする

`Dockerfile` から、イメージを Arcane でビルドする。ビルドの材料は Arcane のコンテナの中の `buildsDirectory`（既定は `/builds`）に置く。この場所は Settings の「ビルド」で、ホストごとに変えられる。Arcane の `compose.yaml` に、ホストのディレクトリのマウントを足しておく。この例では `/builds` にマウントした。

```yaml
    volumes:
      - /var/run/docker.sock:/var/run/docker.sock
      - arcane-data:/app/data
      - /home/alice/arcane/projects:/home/alice/arcane/projects
      - /home/alice/builds:/builds
```

ホストの `~/builds/site` に、`Dockerfile` と `index.html` を置く。

```console
$ ls ~/builds/site
Dockerfile
index.html
```

画面ではサイドバーの Images の下の「ビルド」を開く。「出典」で「ワークスペースフォルダ」を選び、「フォルダを選択してください」から、`/builds` の下のフォルダを選ぶ。

![ビルドの画面。ビルドの内容、エージェント、画像タグを指定し、右にビルドの出力が出る](../images/screen-build.png)

「画像タグ」に `acme/site:1` と入力して「ビルド」を押すと、右の欄にビルドの出力が流れる。「読み込み」を有効にしておけば、できたイメージがホストの Docker に入る。「Push」を有効にすると、登録したレジストリにプッシュする。

CLI ではビルドの材料のディレクトリ（ビルドコンテキスト）を、Arcane のコンテナから見たパスで渡す。ホストのパスではない。

```console
$ arcane-cli images build site --agent 0 -t acme/site:1 --load 2>&1 | tail -n 3

  Error
  build error: build context not found: stat site: no such file or directory
$ arcane-cli images build /builds/site --agent 0 -t acme/site:1 --load 2>&1 | tail -n 3
#6 DONE 0.1s

  ✓ Image built successfully
$ docker images --format '{{.Repository}}:{{.Tag}}' | grep acme
acme/site:1
localhost:5000/acme/web:<none>
```

最初の `site` は Arcane のコンテナの中に `site` というパスがないので失敗した。2 つ目で通った。

ビルドの記録は画面の「ビルド履歴」のタブで見られる。保持する日数は Settings の `buildHistoryRetentionDays`（既定は 30。ソースで確かめた）で決める。ビルドを Depot のサービスに任せるには、`depotProjectId` と `depotToken` を決める。ここでは動かしていない。
