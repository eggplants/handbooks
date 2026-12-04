# `autoApprovers`: ルートを自動で承認する

サブネットルーターや exit node を増やすたびに、管理者が `headscale nodes approve-routes` を実行するのは手間である。`autoApprovers` は、特定のタグが付いたノードが広告した経路を、自動で承認する。

## ポリシーに書く

`tag:router` を付けたノードが広告する `192.168.1.0/24` と、`tag:exit` を付けたノードが申し出る exit node を、承認なしで受け入れる。

```json
{
  "tagOwners": {
    "tag:router": ["alice@"],
    "tag:exit":   ["alice@"]
  },
  "autoApprovers": {
    "routes": {
      "192.168.1.0/24": ["tag:router"]
    },
    "exitNode": ["tag:exit"]
  }
}
```

`tagOwners` に、タグの持ち主が必要である。持ち主でないユーザーはそのタグを付けられず、自動承認の対象にもならない。

## タグ付きの鍵で参加する

経路を広告するノードは `tag:router` を持つ auth key で参加させる。鍵にタグを持たせれば、ノードが自分でタグを申し出なくてよい。

```console
$ headscale preauthkeys create --tags tag:router --reusable --expiration 24h
hskey-auth-xxxxxxxxxxxxxxxxxxxxxxxx
$ tailscale up --login-server http://hs:8080 --auth-key hskey-auth-xxxxxxxxxxxxxxxxxxxxxxxx --advertise-routes=192.168.1.0/24
$ headscale nodes list-routes
ID | Hostname | Approved       | Available      | Serving (Primary)
1  | server   | 192.168.1.0/24 | 192.168.1.0/24 | 192.168.1.0/24   
```

`Approved` の列に、広告した経路が承認の操作なしで入った。headscale は、タグが `autoApprovers` に載っているかを調べて、承認している。

## 自動承認の注意

**自動承認は経路を広告できる人に、経路を使わせる権限まで渡す。** `tagOwners` が広いほど、誰かが `192.168.1.0/24` のような社内の範囲を乗っ取れる。`autoApprovers` で自動承認する範囲は、そのタグを付けられるユーザーを絞ったうえで決める。
