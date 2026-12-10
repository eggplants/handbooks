# 別のホストを管理する

docker01 の Arcane で、2 台目のホスト docker02 のコンテナも見たい。docker02 にも Arcane を入れて、別々の画面を行き来する方法もあるが、1 つの画面にまとめるほうが、あとの作業が楽になる。docker02 には「エージェント」という小さなプログラムを置く。

## エージェントは自分から接続する

エージェントは docker02 の Docker のソケットを読める状態で動き、docker01 のマネージャーに向けて、自分から接続する。docker02 側で、外からの接続を受けるポートを開けなくてよい。マネージャーの画面から出た操作は、この接続を通って docker02 の Docker に届く。

![マネージャーが URL 入りの登録トークンを発行し、人がそれを docker02 のエージェントに渡すと、エージェントがその URL へ自分から接続する](../images/agents-enroll.svg)

エージェントを登録するときに使うのは、マネージャーが発行する「登録トークン」である。トークンには、マネージャーの URL が入っている。エージェントはトークンだけを渡されて、その URL に接続する。

## 登録トークンを作る

サイドバーの「エージェント」を開き、右上の「Add エージェント」を押す。名前（ここでは `docker02`）を入力する。

![新しいエージェントを作る画面。名前の欄に docker02 と入力している](../images/screen-agent-add.png)

「Generate Agent Configuration」を押すと、トークンと、`docker run` のコマンドと、Compose ファイルが出る。

![エージェントの作成に成功した画面。登録トークンと、docker run と Compose のひな形が出ている](../images/screen-agent-config.png)

画面には「この使い捨てトークンは、このエージェントに紐付けられています。今すぐ保存してください。二度と表示されません。」と出る。Compose ファイルのほうをコピーして、docker02 の `~/agent/compose.yaml` に保存する。docker01 にも同じ内容を `~/agent-compose.yaml` として控えた（あとの例でトークンを調べるのに使う）。この本では、画面が出したイメージの `latest` を `v3.2.1` に直した。マネージャーを `v3.2.1` に固定したのと同じく、版をそろえるためである。もう 1 行、`ARCANE_ANALYTICS_ENABLED=false` を足した。エージェントもマネージャーと同じく使用状況の統計（アナリティクス）を送るので、止めるためである（[「Arcane が自分から出す通信」](../ops/privacy.md)）。

```yaml
services:
  arcane-agent:
    image: ghcr.io/getarcaneapp/agent:v3.2.1
    container_name: arcane-agent
    restart: unless-stopped
    environment:
      - ARCANE_AGENT=true
      - ARCANE_AGENT_TRANSPORT=auto
      - ARCANE_ANALYTICS_ENABLED=false
      - ARCANE_AGENT_TOKEN=arc_etkn_（画面に出たトークン）
    volumes:
      - /var/run/docker.sock:/var/run/docker.sock
      - arcane-data:/app/data

volumes:
  arcane-data:
```

トークンの `arc_etkn_` と `.` のあいだの部分はマネージャーの URL を base64 にしたものである。トークンが指す先はデコードすると分かる。

```console
$ t=$(grep -o 'arc_etkn_[^.]*' ~/agent-compose.yaml | cut -d_ -f3); echo "$t==" | base64 -d 2>&1
http://localhost:3552
```

マネージャーの `ARCANE_APP_URL` を `http://localhost:3552` のままにしていたので、このトークンの接続先も `localhost` になった。

## エージェントの起動と接続先 URL の修正

docker02 で、保存した Compose ファイルを起動する。

```console
$ cd ~/agent
$ docker compose up -d
 Volume agent_arcane-data Creating
 Network agent_default Creating
 Volume agent_arcane-data Created
 Network agent_default Created
 Container arcane-agent Creating
 Container arcane-agent Created
 Container arcane-agent Starting
 Container arcane-agent Started
$ docker logs arcane-agent 2>&1 | grep -m1 'enrollment failed'
Dec 09 23:46:33.088 WRN Agent enrollment failed; retrying error="enrollment request failed: Post \"http://localhost:3552/api/agents/enroll\": dial tcp [::1]:3552: connect: connection refused" retryIn=4.483191053s
```

エージェントはトークンの URL に接続しようとして、エージェントのコンテナ自身の `localhost:3552` を呼んでいる。そこには何もないので、接続を断られ、数秒おきにやり直している。マネージャーのコンテナは docker01 で動いていて、エージェントから見た `localhost` は docker01 ではなくエージェント自身を指す。

直すには、マネージャーの `ARCANE_APP_URL` を、docker02 から届く URL にする。ここでは、docker01 のアドレスにした。

```console
$ cd ~/arcane
$ sed -i 's|ARCANE_APP_URL=.*|ARCANE_APP_URL=http://10.89.77.2:3552|' compose.yaml
$ docker compose up -d
 Container arcane Recreate
 Container arcane Recreated
 Container arcane Starting
 Container arcane Started
```

すでに発行したトークンには、古い URL が入ったままである。新しいトークンを発行し直す。画面ではエージェントの詳細で「登録トークンの生成」を押す。このとき、そのエージェントの未使用のトークンは無効になる。エージェントがこのトークンで登録すると、新しい API キーが発行される。ソースでは、接続中のエージェントは切断される。この実験の時点では接続中のエージェントがなく、動かしては確かめていない。

```console
$ t=$(grep -o 'arc_etkn_[^.]*' ~/agent-compose.yaml | cut -d_ -f3); echo "$t==" | base64 -d
http://10.89.77.2:3552
```

トークンの接続先が docker02 から届く URL になった。docker02 の `~/agent/compose.yaml` の `ARCANE_AGENT_TOKEN` を新しいトークンに書き換えて、エージェントを作り直す。ここからは docker02 での操作である。

```console
$ docker compose up -d
 Container arcane-agent Recreate
 Container arcane-agent Recreated
 Container arcane-agent Starting
 Container arcane-agent Started
$ docker logs arcane-agent 2>&1 | grep -m1 'tunnel connected'
Dec 09 23:46:50.921 INF Agent tunnel connected to manager transport=grpc managerAddr=10.89.77.2:3552 environmentId=955bd902-65f3-4ec5-b656-42a7f790e624 sessionId=171508c6-4098-42b4-ad8a-552c15eac53e
$ arcane-cli agents list

┌──────────────────────────────────────┬──────────┬────────────────────────┬────────┬─────────┐
│ ID                                   │ NAME     │ API URL                │ STATUS │ ENABLED │
├──────────────────────────────────────┼──────────┼────────────────────────┼────────┼─────────┤
│ 0                                    │ docker01 │ http://10.89.77.2:3552 │ online │ true    │
│ 955bd902-65f3-4ec5-b656-42a7f790e624 │ docker02 │ agent://docker02       │ online │ true    │
└──────────────────────────────────────┴──────────┴────────────────────────┴────────┴─────────┘

  Showing: 2/2 agents
```

ログの `transport=grpc` は接続の方式である。`ARCANE_AGENT_TRANSPORT=auto` は gRPC で接続し、通らなければ WebSocket に切り替える設定である（付録のとおり）。この環境では gRPC でつながったので、切り替えは動かして確かめていない。

![エージェントの一覧。docker01 は Local、docker02 は gRPC で、どちらも Online で v3.2.1](../images/screen-agents.png)

## 一覧に「エージェント」の列が加わる

ホストを加えると、コンテナ、イメージ、ボリューム、プロジェクトの一覧に「エージェント」の列が加わる。どの行がどのホストのものかは、この列で分かる。表の上にある「エージェント」のフィルターで、ホストを絞り込める。

![Containers の一覧。docker01 と docker02 のコンテナが 1 つの表に並び、エージェントの列でどちらのホストか分かる](../images/screen-containers-agents.png)

CLI で特定のホストを指すときは、`--agent` にエージェントの ID を渡す。docker01 は `0` で、ほかのホストは `arcane-cli agents list` に出る UUID である。名前では指定できない。

## 何台ものホストに同じトークンを使う

最初に作ったトークンは 1 回しか使えない。ホストが多いときは、「エージェント」の画面の「登録トークン」のタブで、使用回数に上限を付けたトークンを作る。

![登録トークンのタブ。docker02 用のトークンは用途 1/1 で使用済みになっている](../images/screen-agent-tokens.png)

「Create 登録トークン」で名前と使用回数を決めて作ったトークンは、複数のホストのエージェントに使える。エージェントは最初の接続で、マネージャーに自分自身を新しいエージェントとして登録する。名前はそのホストのホスト名になる。使用回数を省くと、上限はなくなる。同じホスト名のホストが 2 つあっても、別のエージェントとして登録され、名前は重なる。この節は画面の項目とソースで確かめた。複数のホストでは動かして確かめていない。
