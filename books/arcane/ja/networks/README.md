# ネットワークとポートを調べる、つなぐ

新しいコンテナを `-p 8081:80` で動かそうとしたら、「port is already allocated」と断られた。8081 番を使っているのは、どのコンテナか。ホストが 2 台あれば、台ごとに `docker ps` を打つことになる。Arcane の Networks には、全ホストのポートとネットワークを 1 か所で見る画面がある。

## Ports: 公開しているポートの一覧

サイドバーの Networks の下の「Ports」を開くと、全ホストのコンテナが公開しているポートが、1 つの表に並ぶ。

![Ports の一覧。ホストのポート、コンテナのポート、コンテナの名前、状態が並ぶ](../images/screen-ports.png)

「ホスト・ポート」の列で並べ替えれば、8081 番を持っているコンテナがすぐ分かる。この画面では `shop-web-1`（docker01）である。表の見方は次のとおりである。

- 「エージェント」: コンテナが動いているホスト。8200 番を、docker01 と docker02 の `notes-web-1` が別々に使っているように、ホストが違えば同じ番号が並ぶ
- 「ホスト IP」: 待ち受ける IP アドレス。`0.0.0.0`（IPv4）と `::`（IPv6）は、別の行になる。1 つのポートが 2 行で出るのは、そのためである
- 「Status」: ホストに「公開済み」か、コンテナの中で「露出」しているだけか。`compose.yaml` で `expose` を書いただけのポートは、ホスト側が「未発表」で、露出の扱いになる。`shop-cache-1` の 6379 番がその例である

## トポロジー: つながりを図で見る

「トポロジー」は、ネットワークとコンテナのつながりを図にする。左の青いノードがネットワークで、右の緑のノードがそのネットワークにつながったコンテナである。コンテナのノードには、状態と IP アドレスが出る。

![ネットワーク・トポロジー。ネットワークごとに、つながっているコンテナが並ぶ](../images/screen-topology.png)

右上の「デフォルトのネットワーク」で、`bridge`、`host`、`none` の表示を切り替えられる。図の `notes_default` が 2 つあるのは、第 3 部の実験の途中の状態で、docker01 と docker02 にそれぞれ同じ名前のネットワークがあるからである。ノードを押すと、詳細が出る。

## ネットワークを作ってコンテナをつなぐ

`docker run` で動かした 2 つのコンテナ `na` と `nb` を、専用のネットワーク `backnet` でつなぐ。ホストは CLI の `--agent` で選ぶ。

```console
$ docker exec na ping -c 1 -W 2 nb
ping: bad address 'nb'
$ arcane-cli networks create --name backnet --agent 0

  ✓ Network backnet created successfully
  ID                 142f1999de87c0e3c7651e27e5b99a02e3ea7bbdbfd908cb3c638613b38c1fe6
$ arcane-cli networks connect backnet na --agent 0

  ✓ Container na connected to network backnet
$ arcane-cli networks connect backnet nb --agent 0

  ✓ Container nb connected to network backnet
$ docker exec na ping -c 1 -W 2 nb
PING nb (172.21.0.3): 56 data bytes
64 bytes from 172.21.0.3: seq=0 ttl=64 time=0.053 ms

--- nb ping statistics ---
1 packets transmitted, 1 packets received, 0% packet loss
round-trip min/avg/max = 0.053/0.053/0.053 ms
```

つなぐ前は、名前の `nb` を引けなかった。Docker の既定の `bridge` にはコンテナの名前を引く仕組みがない。`backnet` につないだあとは名前で通じる。ネットワークから外すと、また引けなくなる。

```console
$ arcane-cli networks disconnect backnet nb --agent 0

  ✓ Container nb disconnected from network backnet
$ docker exec na ping -c 1 -W 2 nb
ping: bad address 'nb'
$ arcane-cli networks get backnet --agent 0

  Network Details
  ID                 142f1999de87c0e3c7651e27e5b99a02e3ea7bbdbfd908cb3c638613b38c1fe6
  Name               backnet
  Driver             bridge
  Scope              local
  Created            2026-12-09 23:48
  Internal           false
  Attachable         false
  Ingress            false
  Containers         1
```

外したあとの `networks get` では `Containers` が 1 になり、`backnet` につながっているのは `na` だけである。

`networks create` は `--driver`、`--subnet`、`--gateway`、`--ip-range`、`--internal`（外部につながらないネットワーク）、`--ipv6`、`--attachable`、`--label`、`--opt` のフラグを取る。ここで動かしたのは `--name` だけである。画面から作る手順は動かして確かめていない。

プロジェクトのコンテナのネットワークは、`compose.yaml` の `networks` で決める。ここでの操作は `docker run` で動かしたコンテナのような、Compose の外のコンテナに使う。
