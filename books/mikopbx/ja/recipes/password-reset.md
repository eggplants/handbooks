# 管理画面のパスワードを忘れたとき

前任者が設定した MikoPBX を引き継いだが、管理画面のパスワードが分からない。ログインの画面にはパスワードを再設定するリンクはない。パスワードは MikoPBX のコンソールメニューから最初の状態に戻す。必要なのはコンテナを動かしているホストに入る権限である。

## コンソールメニューを開く

コンテナの中で、コンソールメニューを起動する。

```console
$ docker exec -it mikopbx /etc/rc/console_menu
```

次の画面が出る。

```text
    *** MikoPBX v.2026.9.5 in DOCKER (x64)
        MikoPBX system
    --  PBX console setup  -------------------------------------------------
    >
      [1] Change language
      [2] Network and Connection
      [3] Monitoring and Diagnostics
      [4] System
      [5] Back to status screen
      [6] Console
```

## パスワードを戻す

`4` を押して「System」に入ると、次のメニューになる。

```text
    System
    ========================================================================
    > [1] Reset admin password
      [2] Reboot system
      [3] Check system integrity
      [4] Manage modules
      [5] Go back
```

`1` を押すと確認を求められるので、`y` と答える。

```text
  Do you want reset password? (y/n):
Password successfully reset. New login: admin. New password: admin.
```

ログイン名とパスワードが、どちらも `admin` に戻る。メニューを抜け、管理画面に `admin` でログインすると、新しいパスワードを設定する画面に移る（[「管理画面にログインする」](../basics/login.md)）。

**戻した直後の MikoPBX は、既定のパスワードで誰でも入れる状態になっている。** 戻したら、間を置かずにログインして新しいパスワードを設定する。インターネットから管理画面に届く構成なら、戻す前に、管理画面への接続をホストのファイアウォールで一時的に閉じておく。

## この方法が意味すること

ホストで `docker exec` を実行できる人は、管理画面のパスワードを知らなくても MikoPBX を自由にできる。MikoPBX を守るには、管理画面のパスワードだけでなく、ホストに入れる人を限ることが前提になる。

コンソールメニューではパスワードのほかに、表示の言語、ネットワークの診断、再起動などの操作ができる。管理画面が開かなくなったときの入り口として覚えておくとよい。
