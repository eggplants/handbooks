# Web サービスを特定の人にだけ見せる

社内の管理画面や、開発中の Web サービスを、チームの数人だけに見せたい。公開すると、誰でも開けてしまう。ポリシーで、見せる相手を決める。

## 手順

`alice` の端末（`laptop`）と、`bob` の端末（`phone`）が tailnet にいて、サーバーで Web サービスが 8080 番で動いているとする。サーバーには `tag:web` を付け、`alice` だけに 8080 番を許す。

```json
{
  "tagOwners": {
    "tag:web": ["alice@"]
  },
  "grants": [
    {
      "src": ["alice@"],
      "dst": ["tag:web"],
      "ip":  ["8080"]
    }
  ]
}
```

三台を、それぞれの持ち主の鍵で参加させる。サーバーは `tag:web` を持つ鍵で参加させる。

```console
$ headscale preauthkeys create --user 1 --expiration 1h
hskey-auth-xxxxxxxxxxxxxxxxxxxxxxxx
$ headscale preauthkeys create --user 2 --expiration 1h
hskey-auth-xxxxxxxxxxxxxxxxxxxxxxxx
$ headscale preauthkeys create --tags tag:web --expiration 1h
hskey-auth-xxxxxxxxxxxxxxxxxxxxxxxx
$ tailscale up --login-server http://hs:8080 --auth-key hskey-auth-xxxxxxxxxxxxxxxxxxxxxxxx
$ tailscale up --login-server http://hs:8080 --auth-key hskey-auth-xxxxxxxxxxxxxxxxxxxxxxxx
$ tailscale up --login-server http://hs:8080 --auth-key hskey-auth-xxxxxxxxxxxxxxxxxxxxxxxx
```

## 見え方を確かめる

`alice` の端末からは開ける。

```console
$ curl -s -m 3 http://server:8080/
社内の管理画面
```

`bob` の端末からは、サーバーが tailnet のノードの一覧にも現れない。

```console
$ tailscale status
100.64.0.2  phone  bob  linux  -  
$ curl -s -m 3 http://server:8080/ ; echo "終了コード: $?"
終了コード: 6
```

## 変形と注意

- 見せる相手を増やすときは、`src` に `bob@` を足すか、`groups` で束ねる（[「grants: 通信を許可する」](../acl/grants.md)）
- 見せるポートを増やすときは、`ip` に足す。`*` にすると、すべてのポートが開く
- HTTPS で見せたいときは、`tailscale serve --https` は headscale では使えない。サービスの前に、TLS を終端するものを置く（[「`tailscale serve`: ポートを tailnet に公開する」](../client/serve.md)）
