# 初回ログインと管理者パスワード

起動したばかりの Arcane にブラウザーで接続しても、ログインに使うユーザー名とパスワードが分からない。Arcane は初回の起動で管理者を一人作り、パスワードをファイルに書き出す。

## 初期パスワードを取り出す

最初の管理者のユーザー名は `arcane` で、パスワードはランダムに作られる。マネージャーのコンテナの `/app/data/initial-admin-password` に書かれているので、ホストにコピーして読む。マネージャーのイメージには `cat` がないので、`docker exec` では読めず、`docker compose cp` を使う。

```console
$ cd ~/arcane
$ docker compose cp arcane:/app/data/initial-admin-password .
 arcane Copying arcane:/app/data/initial-admin-password to .
 arcane Copied arcane:/app/data/initial-admin-password to .
$ cat initial-admin-password
AK273BTZ4AMNBS2TBIYSJLH6DX
```

## ログインしてパスワードを変える

ブラウザーで <http://localhost:3552> を開くと、ログイン画面が出る。`arcane` とパスワードを入力する。

![ログイン画面。ユーザー名とパスワードを入力して「Sign in to Arcane」を押す](../images/screen-login.png)

初期パスワードでログインした直後は、ほかの画面には進めず、パスワードの変更を求められる。

![初期パスワードでログインした直後に出る、パスワードの変更画面](../images/screen-password-change.png)

新しいパスワードは既定では 12 文字以上で、大文字、小文字、数字、記号をそれぞれ 1 文字以上含める必要がある。満たさない値は受け付けられない。この条件はシステムの「認証」で変えられる。

変更が済むと、ダッシュボードが開く。以降は新しいパスワードでログインする。

**初期パスワードのファイルはパスワードを変えたあとも `/app/data` に残る。** Arcane はこのファイルを自分では消さない（ソースで確かめた）。マネージャーのイメージには `cat` も `rm` もないので（`--entrypoint` に渡すと、どちらも起動に失敗した）、消すには、同じボリュームをマウントした別のコンテナを使う。消す操作は動かして確かめていない。

## 最初の管理者を自分で決める

初期パスワードを取り出す手間を省き、最初から決めたユーザー名とパスワードで始めることもできる。マネージャーの環境変数に、次の二つを渡す。

| 環境変数 | 内容 |
|---|---|
| `ARCANE_DEFAULT_ADMIN_USERNAME` | 最初の管理者のユーザー名（既定は `arcane`） |
| `ARCANE_DEFAULT_ADMIN_PASSWORD` | 最初の管理者のパスワード。決めなければランダムに作る |

パスワードを決めたときは、ファイルは書き出されず、初回ログインでの変更も求められない。決めたパスワードも上の規則で検査され、合わなければ `invalid ARCANE_DEFAULT_ADMIN_PASSWORD` のエラーになる（ソースで確かめた。動かして確かめていない）。ランダムに作られるパスワードは、この検査の対象ではない。

`ARCANE_DEFAULT_ADMIN_USERNAME` と `ARCANE_DEFAULT_ADMIN_PASSWORD` が使われるのは、ユーザーがまだ一人もいない最初の起動のときである。データベースができたあとに値を変えても、既存の管理者のパスワードは変わらない。パスワードを忘れたときの回復は、[「管理者のパスワードを忘れたとき」](../access/recovery.md)で扱う。

`ARCANE_DEFAULT_ADMIN_DISABLED=true` を指定すると、最初の管理者を作らない。外部のログイン（[「OIDC でシングルサインオンにする」](../access/oidc.md)）だけで運用するときに使う。
