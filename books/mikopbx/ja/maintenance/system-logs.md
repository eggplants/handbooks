# システムログ: 原因を調べる

「さっきの電話が途中で切れた」と言われても、通話履歴に残っているのは結果だけである。なぜ切れたのかはログに書かれている。MikoPBX は Asterisk のログ、Web サーバーのログ、システムのログを `/storage` の下に書き出し、管理画面から読めるようにしている。

## 管理画面で読む

メニューの「システムログ」を開くと、三つのタブがある。

![「システムログ」の「ログの表示」のタブ。ファイルを選び、時間の範囲と語句で絞り込んで読む](../images/screen-syslog.png)

| タブ | できること |
|---|---|
| ログの表示 | ログのファイルを選んで読む。レベルと語句、時間の範囲で絞り込める |
| システムインフォメーション | バージョン、ディスク、ネットワークなど、システムの状態の一覧を表示する |
| ネットワークパケットのキャプチャ | 通信を記録して取得する。ログをまとめて取得するボタンもここにある |

「ログの表示」の「ファイル」で選べる主なログは、次のとおりである。

| ファイル | 内容 | 見るとき |
|---|---|---|
| `asterisk/messages` | Asterisk の警告とエラー | 登録できない、プロバイダーにつながらない |
| `asterisk/verbose` | ダイヤルプランの一手順ごとの記録 | 通話が思った行き先に進まない |
| `asterisk/security_log` | 認証の成功と失敗 | 誰かがパスワードを試していないか |
| `system/messages` | MikoPBX 自身の動作 | 設定を保存しても反映されない |
| `nginx/access.log`、`nginx/error.log` | 管理画面と API へのアクセス | 管理画面が開かない |
| `fail2ban/fail2ban.log` | ブロックの記録 | なぜブロックされたのか |

## 通話を追う

通話が思ったとおりに進まないときは、`asterisk/verbose` でその通話を追う。一つの通話に属する行には `[C-00000004]` のような同じ印が付いている。この印は Asterisk が起動するたびに 1 から振り直されるので、日時と組み合わせて絞り込む。発信ルートの例で使った通話なら、次のように取り出せる。

```console
$ docker exec mikopbx sh -c "grep -F '[C-00000004]' /storage/usbdisk1/mikopbx/log/asterisk/verbose | grep -c '2026-12-03 22:30'"
112
$ docker exec mikopbx sh -c "grep -F '[C-00000004]' /storage/usbdisk1/mikopbx/log/asterisk/verbose | grep '2026-12-03 22:30' | grep 'Dial(' | cut -c1-150"
[2026-12-03 22:30:36] VERBOSE[237018][C-00000004] pbx.c: Executing [9501@SIP-TRUNK-FDB13588-22-outgoing:17] Dial("PJSIP/204-00000007", "PJSIP/501@SIP-
```

一つの通話に 112 行の記録がある。その中から `Dial(` の行を拾うと、どの番号をどこへ発信したかが分かる。通話の印と開始の時刻は通話履歴の API が返す `verbose_call_id` と `start` で調べられる。

## ファイルを直接読む

ログのファイルは `/storage/usbdisk1/mikopbx/log/` の下にある。管理画面を開けないときは、コンテナの中で直接読む。

```console
$ docker exec mikopbx ls /storage/usbdisk1/mikopbx/log
asterisk
debug-cdr-queries.log
debug-mikopbx-queries.log
fail2ban
nats
nginx
php
system
```

`docker logs mikopbx` で読めるのは、起動の経過だけである。動き始めたあとの記録はここのファイルに書かれる。

## 通信を記録する

「ネットワークパケットのキャプチャ」のタブで「開始」を押し、問題の起きる操作をしてから「停止してダウンロード」を押すと、そのあいだの通信の記録が取得できる。Wireshark で開けば、SIP のやり取りを一つずつ確かめられる。音声が聞こえない、片方の声だけ届かない、といった問題の調査に使う。コマンドラインでその場で見る方法は、[「`sngrep` で SIP のやり取りを追う」](../recipes/sngrep.md)で説明する。

同じタブの「すべてのシステム ログをダウンロードする」は、ログを一つのファイルにまとめて取得する。開発元やコミュニティに問題を報告するときに添える。まとめたログには内線番号や相手先の電話番号が含まれるので、渡す相手を選ぶ。
