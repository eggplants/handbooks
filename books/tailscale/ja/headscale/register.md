# ノードの登録: Web 認証と auth key

ノードを tailnet に入れる方法は二つあり、ノードの性格で使い分ける。人が使う端末には Web 認証、人が操作しないサーバーには auth key が向いている。

## ノードの種類

headscale は、Tailscale と同じく、ノードを二種類に分ける。人が使う端末は personal ノードで、所有者は headscale のユーザーである。サーバーのように、チームで管理するものは tagged ノードで、所有者は、特別なユーザー `tagged-devices` になる（[「タグ: サーバーに役割をつける」](../acl/tags.md)）。どちらの登録方法でも、どちらの種類のノードも作れる。

## Web 認証

ノードが `tailscale up --login-server <headscale の URL>` を実行すると、登録用の URL と ID が表示される。管理者がその ID を、所有者にするユーザーとともに `headscale auth register` に渡すと、ノードが登録される。実行例は[「ログインの方法」](../client/login.md)にある。

`headscale auth` には、ほかに `approve` と `reject` がある。これらは認証の要求を、ノードの登録とは別に、許可または拒否する。ここでは動かして確かめていない。

## auth key

auth key は、管理者が先に作っておく鍵である。ノードは承認を待たずに、鍵を渡すだけで登録される。スクリプトで作るサーバーや、コンテナに向いている。

```console
$ headscale users create alice
User created
$ headscale preauthkeys create --user 1 --expiration 1h
hskey-auth-xxxxxxxxxxxxxxxxxxxxxxxx
$ headscale preauthkeys list
ID | Key/Prefix                  | Reusable | Ephemeral | Used  | Expiration          | Created             | Owner
1  | hskey-auth-xxxxxxxxxxxxxxxxxxxxxxxx*** | false    | false     | false | 2026-12-04 14:35:30 | 2026-12-04 13:35:30 | alice
```

鍵は、作ったときに一度だけ全体が表示される。一覧には、先頭の部分と状態だけが出る。鍵の性質は作るときのフラグで決まる。

| フラグ | 内容 |
|---|---|
| `--user` | 鍵で登録したノードの所有者 |
| `--reusable` | 何度でも使える鍵にする。既定は一度だけ |
| `--ephemeral` | 一時的なノードにする |
| `--expiration` | 鍵の有効期間。既定は 1 時間 |
| `--tags` | 鍵で登録したノードに、最初からタグを付ける |

**既定の鍵は一度使うと使えなくなり、一時間で期限が切れる。** 複数のノードを同じ鍵で参加させるときは、`--reusable` を付ける。

## 一時的なノード

`--ephemeral` の鍵で登録したノードは一時的なノードになる。短い時間だけ動くコンテナのように、使い捨てるノードのための機能で、ログアウトすると、すぐに headscale から削除される。接続が途絶えたまま戻らないものは、`node.ephemeral.inactivity_timeout`（既定は 30 分）がたつと削除される。

```console
$ headscale preauthkeys create --user 1 --ephemeral --expiration 1h
hskey-auth-xxxxxxxxxxxxxxxxxxxxxxxx
$ tailscale up --login-server http://hs:8080 --auth-key hskey-auth-xxxxxxxxxxxxxxxxxxxxxxxx
$ headscale nodes list --user alice
ID | Hostname | Name  | MachineKey | NodeKey | User  | Tags | IP addresses      | Ephemeral | Last seen           | Expiration | Connected | Expired
1  | phone    | phone | [1qqpJ]    | [CAh/Z] | alice |      | 100.64.0.1        | true      | 2026-12-04 13:35:32 | N/A        | online    | no     
   |          |       |            |         |       |      | fd7a:115c:a1e0::1 |           |                     |            |           |        
$ tailscale logout
$ headscale nodes list --user alice
ID | Hostname | Name | MachineKey | NodeKey | User | Tags | IP addresses | Ephemeral | Last seen | Expiration | Connected | Expired
```

## 鍵を失効させる

`headscale preauthkeys expire` は、鍵を使えなくする。鍵が漏れたときの対処である。すでに登録されたノードはそのまま残る。
