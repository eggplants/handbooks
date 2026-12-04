# `headscale users` / `headscale nodes`: ユーザーとノードを管理する

ノードが増えると、「この端末は誰のものか」「使われていない端末を片づけたい」という作業が出てくる。ユーザーとノードの管理は、`headscale users` と `headscale nodes` で行う。

## ユーザー

ユーザーは、ノードの所有者の単位である。ポリシーの `alice@` は、このユーザー名を指す。

```console
$ headscale users create bob --display-name "Bob" --email bob@example.com
User created
$ headscale users list
ID | Name | Username | Email           | Created            
1  |      | alice    |                 | 2026-12-04 13:36:12
2  | Bob  | bob      | bob@example.com | 2026-12-04 13:36:24
```

`headscale users rename` は名前を変え、`headscale users destroy` はユーザーを削除する。ポリシーで名前を参照しているときは、先に書き換える。ユーザー名は OIDC を使うなら、メールアドレスの形になることがある（[「OIDC でログインする」](oidc.md)）。

## ノードの一覧

`headscale nodes list` は、ノードの一覧を表で出す。`--user` で所有者を絞れる。

```console
$ headscale nodes list --user alice
ID | Hostname | Name   | MachineKey | NodeKey | User  | Tags | IP addresses      | Ephemeral | Last seen           | Expiration | Connected | Expired
1  | laptop   | laptop | [0ebIw]    | [yva4n] | alice |      | 100.64.0.1        | false     | 2026-12-04 13:36:17 | N/A        | online    | no     
   |          |        |            |         |       |      | fd7a:115c:a1e0::1 |           |                     |            |           |        
2  | server   | server | [6brUr]    | [1FsqV] | alice |      | 100.64.0.2        | false     | 2026-12-04 13:36:22 | N/A        | online    | no     
   |          |        |            |         |       |      | fd7a:115c:a1e0::2 |           |                     |            |           |        
```

列が多いので、機械で読むときは `--output json`（または `yaml`）にする。次は ID と名前と所有者だけを取り出す例である。

```console
$ headscale nodes list --output json | python3 -c 'import json,sys; [print(n["id"], n["name"], n["user"]["name"]) for n in json.load(sys.stdin)]'
1 laptop alice
2 server alice
```

## ノードの名前を変える

`headscale nodes rename` は、MagicDNS の名前になる `Name` を変える。ノードが OS から名乗る `Hostname` は変わらない。

```console
$ headscale nodes rename --identifier 2 web
Node renamed
$ tailscale status
100.64.0.1  laptop  alice  linux  -                                   
100.64.0.2  web     alice  linux  active; direct 198.51.100.20:50834  
```

`laptop` から見た `server` が、`web` の名前で出るようになった。`web.example.com` で届く。

## ノードを失効させる

`headscale nodes expire` は、ノードの認証を失効させる。そのノードは tailnet から外れ、もう一度認証するまで戻れない。端末をなくしたときに、まず行う操作である。

```console
$ headscale nodes expire --identifier 2
Node expired
$ tailscale status
Logged out.
$ headscale nodes list --user alice
ID | Hostname | Name   | MachineKey | NodeKey | User  | Tags | IP addresses      | Ephemeral | Last seen           | Expiration          | Connected | Expired
1  | laptop   | laptop | [0ebIw]    | [yva4n] | alice |      | 100.64.0.1        | false     | 2026-12-04 13:36:17 | N/A                 | online    | no     
   |          |        |            |         |       |      | fd7a:115c:a1e0::1 |           |                     |                     |           |        
2  | server   | web    | [6brUr]    | [1FsqV] | alice |      | 100.64.0.2        | false     | 2026-12-04 13:36:22 | 2026-12-04 13:36:26 | offline   | yes    
   |          |        |            |         |       |      | fd7a:115c:a1e0::2 |           |                     |                     |           |        
```

失効したノードは一覧に残り、`Expiration` に失効の時刻が入り、`Connected` が `offline`、`Expired` が `yes` になる。`node.expiry` を設定すると、ノードは、登録から決まった期間がたつと、同じ状態になる。

## ノードを削除する

`headscale nodes delete` は、ノードを一覧から消す。確認を省くときは `--force` を付ける。

```console
$ headscale nodes delete --identifier 2 --force
Node deleted
$ headscale nodes list
ID | Hostname | Name   | MachineKey | NodeKey | User  | Tags | IP addresses      | Ephemeral | Last seen           | Expiration | Connected | Expired
1  | laptop   | laptop | [0ebIw]    | [yva4n] | alice |      | 100.64.0.1        | false     | 2026-12-04 13:36:17 | N/A        | online    | no     
   |          |        |            |         |       |      | fd7a:115c:a1e0::1 |           |                     |            |           |        
```

## ノードにタグを付ける

`headscale nodes tag` は、ノードにタグを付ける。使い方は[「タグ: サーバーに役割をつける」](../acl/tags.md)で説明した。
