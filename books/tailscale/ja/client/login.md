# ログインの方法

ノードを tailnet に入れる方法は、コントロールサーバーが何を許すかで決まる。headscale では、auth key と、`headscale` コマンドによる承認の二つが使える。SaaS では、これに加えて、ブラウザで外部のアカウントにログインする方法がある。

![auth key ならノードが鍵を渡して即座に参加し、Web 認証なら管理者の承認を待つ](../images/login-flow.svg)

## auth key で参加する

人が操作できないノード（サーバー、コンテナ、スクリプトで作る端末）には、auth key が向いている。管理者が headscale で鍵を作り、ノードに渡す。使い方は[「`tailscale up`: tailnet に参加する」](../basics/up.md)にある。鍵の種類（再利用できるか、期限、一時的なノードか、タグ付きか）は、[「ノードの登録: Web 認証と auth key」](../headscale/register.md)で説明する。

## Web 認証で参加する

鍵を使わずに `--login-server` だけを渡すと、`tailscale up` が登録用の URL を表示して待つ。次の例は、まだ tailnet に入っていない `phone` で実行したものである。コマンドは、承認されるまで終了しない。

```console
$ tailscale up --login-server http://hs:8080

To authenticate, visit:

	http://hs:8080/register/hskey-authreq-xxxxxxxxxxxxxxxxxxxxxxxx
```

URL の末尾がこの登録要求を表す ID である。SaaS ならこの URL をブラウザで開いてログインするが、headscale は、管理者が ID を指定して承認する。

```console
$ headscale auth register --user alice --auth-id hskey-authreq-xxxxxxxxxxxxxxxxxxxxxxxx
Node phone registered
$ tailscale status
100.64.0.1  phone  alice  linux  -  
```

承認された `phone` は、`alice` のノードとして tailnet に入った。**`tailscale up` が登録用の URL を表示するのは、`tailscaled` が登録を始めて最初の一度だけである。** `tailscale up` をいったん止めて実行し直すと、URL が出ずに待ち続けることがあった。そのときは `tailscale up --force-reauth` を試すか、`tailscaled` の状態を消してやり直す。

## `tailscale logout` と `tailscale login`

`tailscale logout` は、ノードの鍵を失効させて、tailnet から離れる。`tailscale down` と違って、ログインの結果が消えるので、戻るには認証し直す必要がある。

```console
$ tailscale logout
$ tailscale status
Logged out.
```

ログインだけを行うコマンドは `tailscale login` で、`up` と違い、接続の設定は変えない。`tailscale login` の引数にも `--login-server` と `--auth-key` を渡せる。

## `tailscale switch`: アカウントを切り替える

一台のノードから、複数の tailnet（アカウント）にログインしたままにして、切り替えることもできる。`tailscale switch --list` が一覧を出し、`tailscale switch <ID>` で切り替える。

```console
$ tailscale switch --list
ID    Tailnet  Account
64f9  hs       alice*
```
