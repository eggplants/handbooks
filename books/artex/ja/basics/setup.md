# 初回設定: 管理者のパスワードを決める

起動したばかりの ARTEX には、パスワードがない。このとき `http://127.0.0.1:8787` を開いた人は誰でも管理者のパスワードを決められる。ポートを公開した数分のうちに、見知らぬ誰かが先に決めてしまえば、その ARTEX はその人のものになる。global edition はこの取り合いを設定トークンで防いでいる。サーバーのログを読める人だけが知っている 32 文字の文字列を、パスワードの設定のときに入力させる。

## 設定トークンを探す

パスワードが決まるまで、ARTEX は起動のたびに設定トークンを作り、ログの `[auth]` の行に出す。トークンの値はここでは伏せた。

```console
$ docker logs artex 2>&1 | grep -E 'Setup token|enter the value|warning'
2026/12/09 21:03:49 [auth] the admin password has not been set yet. Setup token: XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX
2026/12/09 21:03:49 [auth] enter the value above in the "Setup token" field on the first screen (/setup), or send it as setup_token in the POST /api/auth/init body. This token is never sent over the network and is only visible in this console log
2026/12/09 21:03:49 [auth] warning: the admin password has not been set yet and the server is bound to ":8787", so other hosts can connect. Initialisation still requires the setup token, but do not expose this port to external networks until initial setup is complete (default 127.0.0.1:8787)
```

三行目の警告は、コンテナの中で ARTEX が `:8787`（すべてのインターフェース）を待ち受けているときに出る。コンテナの外から届くかどうかは、`docker run` の `-p 127.0.0.1:8787:8787` のような公開の指定で決まる。

未設定のまま ARTEX を起動し直すと、トークンは新しい値に変わる。ログには古い行が残るので、一番下の行を使う。公式の README に載っている `grep '설정 토큰'` は韓国語のログの文言である。既定の英語のログには当たらず、何も出ない。

## 画面で決める

ブラウザで `http://127.0.0.1:8787` を開くと、`/setup` に移る。

![Set up password の画面。Setup token、New password、Confirm password の三つの欄と、Set password and log in のボタンがある](../images/screen-setup.png)

「Setup token」にログの値を貼り、「New password」と「Confirm password」に同じパスワードを入れて、「Set password and log in」を押す。パスワードは 8 文字以上、72 バイト以下にする。ユーザー名は入力する欄がなく、`ARTEX` で固定である。

うまくいくと、そのままログインした状態で、Tasks の画面に移る。うまくいかなかったときは、次の表のように出る。

| 出る文言 | 原因 |
|---|---|
| Enter the setup token | 「Setup token」が空 |
| The password must be at least 8 characters | パスワードが 8 文字に足りない |
| The two passwords don't match | 二つの欄のパスワードが違う |
| The setup token is incorrect. Enter the setup token printed on the [auth] line of the server console log | トークンが違う。ログには `initial setup rejected: setup token mismatch` が出る |
| A password has already been set | すでに誰かが設定した |

最後の表示が出たときは、先に誰かが設定している。ログに `admin password initialised` の行があれば、いつ、どの接続元だったかが分かる。

## 画面を使わずに決める

サーバーを自動で立てるときのために、環境変数が二つある。

`ARTEX_SETUP_TOKEN` は、設定トークンを決まった値にする。ログには値が出ず、「The setup token is the value of environment variable ARTEX_SETUP_TOKEN (not printed to the log)」と書かれる。画面か API で設定するときの値として、自分で決めた文字列を使える。

```console
$ docker logs artex7 2>&1 | grep '\[auth\]'
2026/12/09 21:04:43 [auth] wrote new JWT key to /app/jwt.key
2026/12/09 21:04:43 [auth] the admin password has not been set yet. The setup token is the value of environment variable ARTEX_SETUP_TOKEN (not printed to the log)
2026/12/09 21:04:44 [auth] warning: the admin password has not been set yet and the server is bound to ":8787", so other hosts can connect. Initialisation still requires the setup token, but do not expose this port to external networks until initial setup is complete (default 127.0.0.1:8787)
```

`ARTEX_ADMIN_PASSWORD` は、`/setup` を経ずに、起動時に管理者のパスワードを決める。

```console
$ docker logs artex6 2>&1 | grep '\[auth\]'
2026/12/09 21:04:43 [auth] wrote new JWT key to /app/jwt.key
2026/12/09 21:04:43 [auth] initialised the admin password from environment variable ARTEX_ADMIN_PASSWORD (username ARTEX)
```

この変数が効くのは、パスワードがまだ決まっていないときだけである。同じデータベースで、別の値を入れて起動し直しても、パスワードは変わらない。8 文字に足りない値は無視され、ログに `ignoring ARTEX_ADMIN_PASSWORD because it is shorter than 8 characters; initialise with the setup token instead` と出て、設定トークンの方式に戻る。環境変数の値は `docker inspect` で読めるので、決めたあとは環境変数から外してよい。

## ログインのしくみ

パスワードを決めたあとは、ログイン画面でユーザー名の `ARTEX` とパスワードを入れる。ログイン画面には利用上の注意への同意のチェックボックスもある。[「使ってよい範囲」](../intro/authorized-use.md)で説明した。

ログインに成功すると、ARTEX がトークン（JWT）を発行し、ブラウザは `localStorage` の `artex_token` に保存し、同じ名前の Cookie にも同じ値を 7 日間書く（JavaScript が付けるので、HttpOnly ではない）。トークンの有効期間は 7 日で、切れるとログイン画面に戻る。署名の鍵は実行ファイルと同じ場所の `jwt.key` に置かれる。コンテナでは `/app/jwt.key` で、`data/` のボリュームの外にある。

- コンテナを `docker restart` で再起動しても、鍵は残り、トークンは使い続けられる。
- コンテナを作り直す（`docker rm` して `docker run` する）と、鍵が作り直されて、発行済みのトークンは使えなくなる。パスワードは PostgreSQL に残っているので、設定し直しは要らない。ログインし直せばよい。

ログインに続けて 5 回失敗すると、6 回目から `429` が返り、冷却に入る。冷却は 30 秒から始まり、失敗を重ねるたびに倍になって、最大 10 分である。冷却中は正しいパスワードでも `429` になる。数えるのは接続元のアドレスごとで、`X-Forwarded-For` は信用しない。リバースプロキシの後ろに置くと、すべての接続が同じアドレスに見える点に注意する。詳しくは[「アクセスの制限: バインドアドレスと CORS」](../ops/network.md)で説明する。

パスワードを変えるときと、忘れたときは、[「パスワードを忘れたとき」](../ops/password.md)にある。
