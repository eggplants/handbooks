# 管理者のパスワードを忘れたとき

管理者のパスワードを忘れた。ほかの管理者もいない。Arcane の画面には、パスワードを忘れたときのリンクがない。ログインできないまま、どうやって入り直すか。マネージャーのコンテナの中でコマンドを動かすと、管理者のパスワードを設定し直せる。

## 再設定を許す

このコマンドは既定では無効である。Arcane のコンテナに、環境変数 `ARCANE_ALLOW_CLI_PASSWORD_RESET=true` を渡して、起動し直さないと使えない。

```console
$ docker exec arcane /app/arcane admin reset-password --username arcane
Error: CLI password reset is disabled; set ARCANE_ALLOW_CLI_PASSWORD_RESET=true to enable it
```

「CLI password reset is disabled」と断られる。常に有効にしておくと、コンテナの中に入れる人が、管理者のパスワードを変えられてしまう。必要なときだけ、環境変数を足して、終わったら外す。

## `admin reset-password`: パスワードを再設定する

環境変数を足して Arcane を起動し直したあとで、もう一度実行する。コマンドは新しいパスワードを、端末から対話で受け取る。引数では渡せない。`docker exec` に `-it` を付けて、端末をつなぐ。

```console
$ docker exec -it arcane /app/arcane admin reset-password --username arcane
2026/12/10 00:27:50 INFO Resolved database migration state provider=sqlite currentVersion=128 requiredVersion=128
2026/12/10 00:27:50 INFO Database schema is up to date provider=sqlite migrationVersion=128
New password:
Confirm new password:
Error: password must be at least 12 characters and include an uppercase letter, a lowercase letter, a number, and a symbol
```

パスワードの条件を満たさないと、ここで止まる。条件はシステムの下の「認証」の「概要」で決めたものである（既定は、12 文字以上で、大文字、小文字、数字、記号を含む）。条件を満たせば、再設定できる。

```console
$ docker exec -it arcane /app/arcane admin reset-password --username arcane
2026/12/10 00:27:51 INFO Resolved database migration state provider=sqlite currentVersion=128 requiredVersion=128
2026/12/10 00:27:51 INFO Database schema is up to date provider=sqlite migrationVersion=128
New password:
Confirm new password:
Password reset successfully for global administrator "arcane"
```

再設定できるのは、マネージャー全体に Admin ロールを割り当てられたユーザー（グローバルな管理者）だけである。存在しないユーザー名を渡すと、`global administrator "nobody" not found` で断られた。ロールが Viewer のユーザーを渡したときは、`does not have effective global administrator permissions` で断られた。どちらもパスワードの入力のあとに断られる。

再設定したパスワードで、すぐにログインできる。

## ログイン中のセッションが切れるまでの遅れ

再設定すると、そのユーザーのログイン中のセッションは、すべて無効になる。ただし、すぐには切れない。Arcane は確かめたトークンを 60 秒のあいだ覚えていて（ソースで確かめた）、そのあいだは再設定のあとでも同じクッキーを受け付ける。覚えている時間が過ぎると、401 になる。パスワードが漏れた疑いで再設定するときは、再設定のあとで 70 秒ほど待つ。次の例は再設定の前、直後、70 秒待ったあとに、同じクッキーで `/api/auth/me` を呼んだ結果である。

```console
$ curl -s -c old.jar -X POST localhost:3552/api/auth/login -H 'Content-Type: application/json' -d '{"username":"arcane","password":"Arcane-alice-2026"}' | jq -c '{success}'
{"success":true}
$ curl -s -b old.jar -o /dev/null -w '再設定の前: %{http_code}\n' localhost:3552/api/auth/me
再設定の前: 200
$ docker exec -it arcane /app/arcane admin reset-password --username arcane
2026/12/10 00:27:52 INFO Resolved database migration state provider=sqlite currentVersion=128 requiredVersion=128
2026/12/10 00:27:52 INFO Database schema is up to date provider=sqlite migrationVersion=128
New password:
Confirm new password:
Password reset successfully for global administrator "arcane"
$ curl -s -b old.jar -o /dev/null -w '再設定の直後: %{http_code}\n' localhost:3552/api/auth/me
再設定の直後: 200
$ curl -s -b old.jar -o /dev/null -w '70 秒後: %{http_code}\n' localhost:3552/api/auth/me
70 秒後: 401
```

## `admin reset-mfa`: 多要素認証を解除する

パスキーによる多要素認証を設定したユーザーが、パスキーを失ったときは、`docker exec -it arcane /app/arcane admin reset-mfa --username <ユーザー名>` で解除する。環境変数 `ARCANE_ALLOW_CLI_MFA_RESET=true` が要る。実行すると、パスキーの多要素認証と、回復コードを無効にして、そのユーザーのセッションをすべて取り消す。実行の前に、`RESET` と入力するよう求められる。このコマンドは動かして確かめていない。

## 終わったら環境変数を外す

環境変数を外して、Arcane を起動し直す。
