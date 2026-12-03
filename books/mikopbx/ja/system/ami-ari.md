# AMI と ARI: 外部のプログラムから Asterisk を操作する

着信があったら顧客の情報を画面に出したい。通話の状態を監視の仕組みに取り込みたい。こうした連携には MikoPBX の中の Asterisk が持つ二つのインターフェースが使われてきた。AMI と ARI である。

| | AMI（Asterisk Manager Interface） | ARI（Asterisk REST Interface） |
|---|---|---|
| つなぎ方 | TCP の 5038 番に接続し、テキストでやり取りする | HTTP と WebSocket で、8088 番（HTTPS は 8089 番）につなぐ |
| 得意なこと | 通話の出来事を受け取る。発信させる | 通話の一つ一つを、自分のプログラムで制御する |
| 最初の状態 | 有効 | 無効 |

どちらも Asterisk を直接操作する接続口で、MikoPBX の設定を変えるためのものではない。従業員を足す、ルートを変えるといった設定の操作には、REST API を使う（[「API キー: REST API を呼び出す」](api-keys.md)）。

## AMI のユーザーを作る

メニューの「AMIアクセス」（二つあるときは上のほう）を開くと、AMI のユーザーの一覧が出る。見本として `1cami` というユーザーが入っている。

![AMI のユーザーの一覧。権限の種類ごとに、読み取り（R）と書き込み（W）が表示される](../images/screen-ami-list.png)

「AMIユーザーを追加」を押し、ユーザー名、パスワード、権限を決める。権限は種類ごとに、読み取りと書き込みを別々に与える。読み取りはその種類の出来事を受け取る権限である。書き込みはその種類の操作を実行する権限である。

| 権限の種類 | 関わるもの |
|---|---|
| call | 通話の開始、終了、状態の変化 |
| cdr | 通話の記録 |
| originate | 発信をさせる操作 |
| reporting | システムの状態の問い合わせ |
| command | Asterisk のコマンドの実行 |
| system | Asterisk そのものの操作 |

**書き込みの `command` と `originate` は強い権限である。** `command` があれば Asterisk のコマンドを何でも実行でき、`originate` があれば任意の番号に発信させられる。連携先が必要とするものだけを与え、「ネットワークフィルタ」で接続元も限っておく。

## AMI につないでみる

読み取りに `call`、`reporting`、`system`、`command`、書き込みに `command` を与えた `monitor` というユーザーを作った。AMI はテキストのプロトコルなので、`nc` で確かめられる。ログインし、コマンドを一つ実行して、ログオフする。

```console
$ printf 'Action: Login\r\nUsername: monitor\r\nSecret: %s\r\n\r\nAction: Command\r\nCommand: core show channels count\r\n\r\nAction: Logoff\r\n\r\n' "$AMI_SECRET" \
    | nc -w 3 172.17.0.2 5038
Asterisk Call Manager/11.0.0
Response: Success
Message: Authentication accepted

Event: FullyBooted
Privilege: system,all
Uptime: 333
LastReload: 14
Status: Fully Booted

Response: Success
Message: Command output follows
Output: 0 active channels
Output: 0 active calls
Output: 0 calls processed

Response: Goodbye
Message: Thanks for all the fish.
```

`172.17.0.2` は MikoPBX のアドレスである。与えていない権限の操作を送ると、`Response: Error` と `Message: Permission denied` が返る。

## ARI を有効にする

ARI は最初は無効になっている。「一般設定」の「AMI&ARI」のタブで ARI を使う設定にすると、メニューに ARI のユーザーの画面が現れる。日本語の表示ではこの項目も「AMIアクセス」と表示される。

ユーザーを作ると、ユーザー名とパスワードで ARI を呼び出せる。URL には `/asterisk` という前置きが付く。

```console
$ curl -s -u "acme-app:$ARI_PASSWORD" http://127.0.0.1:8088/asterisk/ari/endpoints/PJSIP/204
{
  "technology": "PJSIP",
  "resource": "204",
  "state": "online",
  "channel_ids": []
}
```

この例はコンテナの中から呼び出している。外から使うには 8088 番か 8089 番のポートが届くようにし、ファイアウォールの「AJAM,WebRTC,ARI」の列で接続元を限る。

ユーザーのフォームの「アプリ」は、そのユーザーが使える Stasis アプリケーションの名前を限る欄である。空なら制限しない。

## AJAM

「AMI&ARI」のタブにある AJAM は、AMI と同じ操作を HTTP 越しに行うためのインターフェースで、ARI と同じポートを使う。古い連携のソフトウェアが使っていることがある。使っていなければ、オフにしてよい。
