# DNS の設定

MagicDNS の名前の付け方と、名前を引くサーバーは、headscale の `dns` の項で決まる。ノードの側の動きは[「MagicDNS: 名前で呼ぶ」](../client/dns.md)で説明した。

## `dns` の項

本書の環境の設定は次のとおりである。

```console
$ sed -n '/^dns:/,/^unix_socket:/p' /etc/headscale/config.yaml | grep -v -e '^\s*#' -e '^\s*$'
dns:
  magic_dns: true
  base_domain: example.com
  override_local_dns: true
  nameservers:
    global:
      - 1.1.1.1
      - 1.0.0.1
      - 2606:4700:4700::1111
      - 2606:4700:4700::1001
    split: {}
  search_domains: []
  extra_records_path: /var/lib/headscale/extra-records.json
unix_socket: /var/run/headscale/headscale.sock
```

| キー | 内容 |
|---|---|
| `magic_dns` | MagicDNS を有効にする。ノードの名前を引けるようになる |
| `base_domain` | ノードの名前に付くドメイン。`<ノード名>.<base_domain>` が名前になる |
| `override_local_dns` | ノードの DNS を、配った設定で置き換える。`false` なら、ノードの元の DNS が残る |
| `nameservers.global` | tailnet の外の名前を引くときの問い合わせ先 |
| `nameservers.split` | ドメインごとに問い合わせ先を替える（split DNS） |
| `search_domains` | ノードに配る検索ドメイン |
| `extra_records` | MagicDNS に足す、独自の A、AAAA レコード |
| `extra_records_path` | 同じ内容を JSON のファイルで置く。ファイルの変更は、headscale が検出する |

**`base_domain` は、実在するドメインにしてはならない。** `example.com` を指定すれば、tailnet の中で `example.com` の名前がすべて解決されるので、実在する `example.com` のサイトは、そのノードから見えなくなる（[「MagicDNS: 名前で呼ぶ」](../client/dns.md)）。`server_url` のドメインとも、重ならない名前にする。

## 独自のレコードを足す

MagicDNS はノードの名前のほかに、独自の名前を引けるようにできる。たとえば、`server` の上で複数のサービスを動かしていて、`grafana.example.com` のような名前でそれぞれに届かせたい、という場合に使う。使えるのは A と AAAA のレコードだけである。

JSON のファイルに、名前と値を書く。

```json
[
  {
    "name": "grafana.example.com",
    "type": "A",
    "value": "100.64.0.2"
  }
]
```

設定の `dns.extra_records_path` に、このファイルの絶対パスを書く。ファイルは、headscale が変更を検出するので、書き換えたときに再起動は要らない。本書の環境はこの設定を最初から有効にしてあり、ファイルは空の配列（`[]`）だった。

**`dns.extra_records` と `dns.extra_records_path` は、同時に指定できない。** 雛形には空の `extra_records: []` が書かれているので、パスを指定するときは、その行を消す。残したまま起動すると、headscale は、二つは同時に指定できないという設定エラーを出して終了する。

ファイルに上のレコードを書いて、名前を引く。

```console
$ tailscale dns query grafana.example.com
DNS query for "grafana.example.com" (A) using internal resolver:

Multiple resolvers available:
  - https://cloudflare-dns.com/dns-query
  - 1.1.1.1
  - 1.0.0.1
  - 2606:4700:4700::1111
  - 2606:4700:4700::1001

Response code: RCodeSuccess

Name                  TTL  Class      Type   Body
----                  ---  -----      ----   ----
grafana.example.com.  5    ClassINET  TypeA  100.64.0.2
$ ping -c 1 grafana.example.com
PING grafana.example.com (100.64.0.2) 56(84) bytes of data.
64 bytes from grafana.example.com (100.64.0.2): icmp_seq=1 ttl=64 time=1.76 ms

--- grafana.example.com ping statistics ---
1 packets transmitted, 1 received, 0% packet loss, time 0ms
rtt min/avg/max/mdev = 1.756/1.756/1.756/0.000 ms
```

## split DNS

社内のドメインだけを、社内の DNS に聞かせたいときは、`nameservers.split` に、ドメインと問い合わせ先を書く。

```yaml
dns:
  nameservers:
    split:
      corp.example.net:
        - 192.168.1.53
```

`tailscale dns status` の `Split DNS Routes` に、設定した経路が出る。
