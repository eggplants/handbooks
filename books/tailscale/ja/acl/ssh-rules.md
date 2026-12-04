# `ssh` ルール: 誰がどのユーザーで入れるか

Tailscale SSH を有効にしたノードでも、ポリシーに `ssh` ルールがなければ、誰も入れない（[「`tailscale ssh`: 鍵なしで SSH する」](../client/ssh.md)）。ルールは「どのノードから」「どのノードへ」「どの OS ユーザーとして」入れるかを書く。

## ルールの形

```json
{
  "ssh": [
    {
      "action": "accept",
      "src":    ["autogroup:member"],
      "dst":    ["tag:server"],
      "users":  ["alice", "root"]
    }
  ]
}
```

| キー | 内容 |
|---|---|
| `action` | `accept` なら、そのまま通す。`check` なら、接続のたびに、再認証を求める |
| `src` | 入る側のノード。`grants` と同じ書き方 |
| `dst` | 入られる側のノード。`tag:`、`autogroup:self` など |
| `users` | 入られる側の OS のユーザー名。`autogroup:nonroot` は、`root` 以外のすべてのユーザーを指す |

人のノードを `dst` にするときは、`autogroup:self` を書いて、同じ人の別のノードからだけを許すのが基本になる。サーバーのようなタグ付きのノードは、`tag:` で指定する。

## OS ユーザーを絞る

`server` に `tag:server` を付けて、`alice` だけに入ることを許すルールを書く。

```json
{
  "tagOwners": {
    "tag:server": ["alice@"]
  },
  "ssh": [
    {
      "action": "accept",
      "src":    ["autogroup:member"],
      "dst":    ["tag:server"],
      "users":  ["alice"]
    }
  ]
}
```

```console
$ tailscale ssh alice@server whoami
alice
$ tailscale ssh root@server whoami
tailscale: tailnet policy does not permit you to SSH as user "root"
Connection closed by UNKNOWN port 65535
```

`alice` では入れて、`root` では拒まれた。ポリシーの書き換えは `tailscaled` を再起動しなくても、すぐに効く。

## `action: check` の再認証

`check` は、ログインの直前にもう一度、本人であることを確かめる。確認の期限は `checkPeriod` で決め、期限が切れるまでは、再認証なしで入れる。本書の環境では再認証をブラウザで行う流れを試していない。

## 規則を検査する

headscale にはポリシーに `tests` や `sshTests` を書いて、規則が意図どおりかを、適用する前に検査する機能がある。`headscale policy check` を、データベースを直接開く `--bypass-grpc-and-access-database-directly` 付きで実行すると、これらを評価する。
