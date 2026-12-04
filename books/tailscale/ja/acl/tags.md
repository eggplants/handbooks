# タグ: サーバーに役割をつける

ポリシーを「`alice@` のノード」のように人で書くと、サーバーの置き場所を変えるたびに、規則を書き直すことになる。サーバーには、人ではなく役割で名前を付けたい。タグはノードに付ける役割の名前で、`tag:server`、`tag:db` のように `tag:` で始める。

![personal ノードは人が所有し、タグ付きノードは役割が所有する](../images/tags.svg)

## 個人のノードとタグ付きのノード

tailnet のノードは二種類に分かれる。ラップトップや携帯のように、人が所有する端末は personal ノードで、headscale では、その人のユーザーが所有者になる。サーバーのように、チームで管理する機械は、タグ付きのノードで、所有者は、特別なユーザー `tagged-devices` になる。ノードにタグを付けると、所有者が人からタグに替わる。

## タグの持ち主を決める

タグは誰でも付けられるわけではない。ポリシーの `tagOwners` で、そのタグを付けてよいユーザーを決める。

```json
{
  "tagOwners": {
    "tag:server": ["alice@"]
  },
  "grants": [
    {
      "src": ["autogroup:member"],
      "dst": ["tag:server"],
      "ip":  ["8080"]
    }
  ]
}
```

## 既存のノードにタグを付ける

`headscale nodes tag` で、ノードにタグを付ける。`server`（ID は 2）を `tag:server` にする。

```console
$ headscale nodes tag --identifier 2 --tags tag:server
Node updated
$ headscale nodes list --output json | python3 -c 'import json,sys; [print(n["name"], n["user"]["name"], n.get("tags")) for n in json.load(sys.stdin)]'
laptop alice None
server tagged-devices ['tag:server']
$ tailscale status
100.64.0.1  laptop  alice              linux  -  
100.64.0.2  server  userid:2147455555  linux  -  
```

`server` の所有者は `alice` から `tagged-devices` に替わった。ただし、`laptop` の `tailscale status` では、所有者の欄が名前ではなく `userid:2147455555` のような数値で出た。所有者が替わったことは、headscale の一覧で確かめられる。`tailscale whois` には、タグが出る。

```console
$ tailscale whois 100.64.0.2
Machine:
  Name:          server.example.com
  ID:            2
  Addresses:     [100.64.0.2/32 fd7a:115c:a1e0::2/128]
  Tags:          tag:server
```

**`tagOwners` に書いていないタグは付けられない。** 次のように、持ち主が決まっていないタグを付けようとすると、headscale が拒む。

```console
$ headscale nodes tag --identifier 2 --tags tag:db
Error: setting tags: rpc error: code = InvalidArgument desc = requested tags [tag:db] are invalid or not permitted
```

## 参加するときにタグを付ける

サーバーを作るたびに、あとからタグを付けるのは面倒である。参加に使う auth key に、タグを持たせると、その鍵で参加したノードは、最初からタグ付きになる。

```console
$ headscale preauthkeys create --tags tag:server --expiration 1h
hskey-auth-xxxxxxxxxxxxxxxxxxxxxxxx
```

`tailscale up` に `--advertise-tags tag:server` を渡して、自分でタグを申し出る方法もある。headscale は、申し出たユーザーが `tagOwners` に載っているかを調べてから、タグを付ける。

## タグ付きのノードを personal に戻す

タグ付きのノードを personal に戻すには、タグを外した状態で、認証し直す。`tailscale up --advertise-tags= --force-reauth` で再認証して、`headscale auth register --user <ユーザー>` で承認する。このとき、これまでのタグはすべて消える。

## タグ付きノードの制限

タグ付きのノードは、personal ノードへの Tailscale SSH が許されない（[「`ssh` ルール: 誰がどのユーザーで入れるか」](ssh-rules.md)）。サーバーから人の端末へ入る向きは、塞がれている。
