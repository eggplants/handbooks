# 自宅のサーバーに外から SSH で入る

自宅のサーバーに外出先から入りたいが、ルーターで 22 番を公開したくない。公開すると、世界中から総当たりの試行が届く。サーバーを tailnet に入れ、Tailscale SSH で、自分のノードからだけ入れるようにする。

## 手順

サーバーには役割を表すタグ `tag:home` を付け、自分（`alice`）の端末からだけ SSH を許す。ポリシーは次のとおりである。

```json
{
  "tagOwners": {
    "tag:home": ["alice@"]
  },
  "ssh": [
    {
      "action": "accept",
      "src":    ["alice@"],
      "dst":    ["tag:home"],
      "users":  ["alice"]
    }
  ]
}
```

サーバーは、`tag:home` を持つ auth key で参加させ、SSH のサーバーとして動かす。ラップトップは、ふつうの鍵で参加させる。

```console
$ headscale preauthkeys create --user 1 --expiration 1h
hskey-auth-xxxxxxxxxxxxxxxxxxxxxxxx
$ tailscale up --login-server http://hs:8080 --auth-key hskey-auth-xxxxxxxxxxxxxxxxxxxxxxxx
$ headscale preauthkeys create --tags tag:home --expiration 1h
hskey-auth-xxxxxxxxxxxxxxxxxxxxxxxx
$ tailscale up --login-server http://hs:8080 --auth-key hskey-auth-xxxxxxxxxxxxxxxxxxxxxxxx --ssh
```

## 外から入る

`laptop` から、サーバーに SSH で入る。

```console
$ tailscale ssh alice@server hostname
server
```

サーバーの 22 番はインターネットに公開していない。`tailscaled` が、tailnet の側のアドレスの 22 番を受け持つので、OS の `sshd` が動いていなくてもよい。

## 変形と注意

- 別のユーザーでも入れたいときは、`users` に名前を足す。`root` を許すと、サーバーの管理者権限が、`alice` の端末を持つ人に渡る
- 接続のたびに再認証を求めるには、`action` を `check` にする（[「`ssh` ルール: 誰がどのユーザーで入れるか」](../acl/ssh-rules.md)）
- 普通の `ssh` コマンドからも、`ssh alice@server` で入れる
- ラップトップが失われたときは、`headscale nodes expire` で、そのノードを失効させる（[「`headscale users` / `headscale nodes`: ユーザーとノードを管理する」](../headscale/users-nodes.md)）
