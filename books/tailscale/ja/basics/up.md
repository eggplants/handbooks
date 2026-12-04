# `tailscale up`: tailnet に参加する

`tailscaled` を起動しただけのノードはどの tailnet にも入っていない。`tailscale up` で認証を済ませると、ノードが tailnet に加わる。

## 準備: 参加を許す側の作業

headscale のユーザーと、参加のための鍵を、管理者が先に用意する。鍵は auth key と呼ばれ、ブラウザを開けないノードでも、鍵を渡すだけで参加できる。`--reusable` は、一つの鍵で複数のノードを参加させる指定で、`--expiration` は鍵の有効期間である。

```console
$ headscale users create alice
User created
$ headscale preauthkeys create --user 1 --reusable --expiration 24h
hskey-auth-xxxxxxxxxxxxxxxxxxxxxxxx
```

ユーザーと鍵の詳しい扱いは、[「ノードの登録: Web 認証と auth key」](../headscale/register.md)で説明する。

## 参加する

参加するノードで、`--login-server` にコントロールサーバーのアドレスを、`--auth-key` に鍵を渡す。`--login-server` は、Tailscale 社のサービスに参加するときは要らない。まず `laptop` で実行する。

```console
$ tailscale up --login-server http://hs:8080 --auth-key hskey-auth-xxxxxxxxxxxxxxxxxxxxxxxx
```

成功したときの出力はない。入ったかどうかは `tailscale status` で見る。

```console
$ tailscale status
100.64.0.1  laptop  alice  linux  -  
```

先頭の行が自分自身で、左から IP アドレス、ノードの名前、所有者、OS、通信の状態の順に並ぶ。続けて `server` も同じ鍵で参加させる。

```console
$ tailscale up --login-server http://hs:8080 --auth-key hskey-auth-xxxxxxxxxxxxxxxxxxxxxxxx
$ tailscale status
100.64.0.2  server  alice  linux  -  
100.64.0.1  laptop  alice  linux  -  
```

`server` の一覧には、先に参加していた `laptop` が現れている。ノードの名前は OS のホスト名から付く。別の名前にしたいときは `--hostname` を渡す。

## ブラウザでログインする

auth key を使わずに `tailscale up` だけを実行すると、ログイン用の URL が表示される。ブラウザでその URL を開き、認証を済ませるまで、コマンドは待ち続ける。SaaS ではこの方法が標準である。headscale でも URL は開けるが、管理者が `headscale` コマンドでノードを承認する（[「ノードの登録: Web 認証と auth key」](../headscale/register.md)）。

**`tailscale up` に新しい設定を足すときは、すでに指定している設定も、すべて書き直す必要がある。** 一部だけを変えたいときは、`tailscale set` を使う（[「`tailscale up` / `tailscale set`: 設定を変える」](../client/up-set.md)）。
