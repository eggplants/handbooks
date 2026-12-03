# 再起動と停止

設定を保存したのに反映されない、動きがおかしい。そう感じたときにまず考えるのが再起動だが、PBX の再起動は進行中の通話をすべて切る。押す前に、誰かが話していないかを確かめたい。

## 管理画面から再起動する

メニューの「再起動」を開くと、進行中の通話の一覧と、二つのボタンが出る。通話がなければ「現在アクティブな通話はありません。」と表示される。

![「再起動」の画面。上に二つのボタン、下に進行中の通話が表示される](../images/screen-restart.png)

| ボタン | 動き |
|---|---|
| MikoPBX をリロードします | MikoPBX 全体を再起動する |
| MikoPBX をオフにする | MikoPBX を停止する |

**Docker ではどちらのボタンを押しても、コンテナが終了する。** MikoPBX の再起動はコンテナの中の全体を終わらせる動作だからである。そのあとどうなるかはコンテナの再起動ポリシーで決まる。

| 再起動ポリシー | 「MikoPBX をリロードします」を押したあと |
|---|---|
| 指定なし（`docker run` の既定） | コンテナは止まったままになる。`docker start mikopbx` で起動する |
| `restart: unless-stopped` や `always` | Docker がコンテナを起動し直す。結果として再起動になる |

[「MikoPBX の導入」](../intro/install.md)の `compose.yaml` は `restart: unless-stopped` を指定しているので、ボタンで再起動できる。「MikoPBX をオフにする」も Docker から見ればコンテナの終了なので、このポリシーのコンテナは Docker が起動し直す。止めたままにしたいときは、下の `docker compose stop` を使う。再起動ポリシーのないコンテナでこのボタンを押すと、管理画面ごと止まり、ホストに入って起動し直すまで電話が使えなくなる。

## コマンドで再起動する

Docker で動かしているなら、Docker のコマンドで操作するのが確実である。

```console
$ docker restart mikopbx
mikopbx
```

Docker Compose なら `docker compose restart`、止めるなら `docker compose stop`、起動するなら `docker compose start` を使う。起動には 40 秒ほどかかり、そのあいだは電話が使えない。

## Asterisk だけを起動し直す

通話の処理だけをやり直したいときは、Asterisk だけを起動し直せる。

```console
$ docker exec mikopbx asterisk -rx 'core restart now'
```

Asterisk は十数秒で戻り、電話機は次の登録の更新でつながり直す。この場合も、進行中の通話は切れる。通話が終わるのを待ってから起動し直したいときは、`core restart now` の代わりに `core restart gracefully` を使う。

## 毎晩の再起動

「一般設定」の「毎晩 PBX を再起動」をオンにすると、夜間に自動で再起動する。長く動かし続けると調子が悪くなる環境での対処として用意されている。Docker で使うなら、再起動ポリシーを指定したコンテナに限る。
