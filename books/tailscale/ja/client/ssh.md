# `tailscale ssh`: 鍵なしで SSH する

サーバーごとに公開鍵を配り、`authorized_keys` を管理するのは、台数が増えると手に負えなくなる。Tailscale SSH は tailnet への参加そのものを認証として扱い、鍵を配らずに SSH でログインさせる。

## 受け入れる側で有効にする

SSH のサーバーとして受け入れるノードで、`--ssh` を有効にする。

```console
$ tailscale set --ssh
```

ポリシーに SSH のルールがなければ、有効にしても、接続は拒まれる。

```console
$ tailscale ssh alice@server hostname
tailscale: tailnet policy does not permit you to SSH to this node
Connection closed by UNKNOWN port 65535
```

「tailnet のポリシーが、このノードへの SSH を許していない」というメッセージである。ルールの書き方は[「`ssh` ルール: 誰がどのユーザーで入れるか」](../acl/ssh-rules.md)で説明する。ここでは、同じユーザーのノード間なら、`root` 以外のユーザーでも `root` でも入れるルールを置いた。

```json
{
  "ssh": [
    {
      "action": "accept",
      "src": ["autogroup:member"],
      "dst": ["autogroup:self"],
      "users": ["autogroup:nonroot", "root"]
    }
  ]
}
```

## 接続する

`tailscale ssh <ユーザー>@<ノード>` で接続する。ノードの名前は MagicDNS で引ける。

```console
$ tailscale ssh alice@server hostname
server
$ tailscale ssh root@server id
uid=0(root) gid=0(root) groups=0(root)
```

普通の `ssh` コマンドからも使える。`tailscaled` が、ノードの Tailscale アドレスの 22 番への接続を受け持つので、OS の `sshd` が動いていなくてよい。

```console
$ ssh -o StrictHostKeyChecking=accept-new alice@server hostname
server
Warning: Permanently added 'server' (ED25519) to the list of known hosts.
```

ポリシーが許していないユーザーでは、接続できない。

```console
$ tailscale ssh bob@server hostname
tailscale: tailnet policy does not permit you to SSH as user "bob"
Connection closed by UNKNOWN port 65535
```

## ホスト鍵

Tailscale SSH のサーバーのホスト鍵は `tailscaled` が管理し、コントロールサーバーを通してほかのノードに伝わる。`tailscale ssh` は、その鍵で接続先を確かめる。
