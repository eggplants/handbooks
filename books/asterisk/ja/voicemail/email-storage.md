# メール通知と保存先

留守番電話の録音を、席に戻って電話機で聞くだけでなく、メールで受け取りたい。出先のスマートフォンで、録音を再生したい。

## メールで知らせる

`voicemail.conf` の `[general]` に、`attach=yes` と、メールを送るコマンド（`mailcmd`）を書く。`mailcmd` は、Asterisk がメールの全文を標準入力に渡して実行するコマンドで、既定は `/usr/sbin/sendmail -t` である。この環境にはメールサーバーがないので、メールの全文をファイルに保存するだけの小さなスクリプトを `mailcmd` にして、通知の内容を確かめる。

```console
$ bash -c "printf '#!/bin/sh\ncat > /tmp/last-mail.txt\n' > /usr/local/bin/mail-to-file && chmod +x /usr/local/bin/mail-to-file"
$ sed -i 's/^attach=no/attach=yes\nmailcmd=\/usr\/local\/bin\/mail-to-file/' /etc/asterisk/voicemail.conf
$ sed -n 1,9p /etc/asterisk/voicemail.conf
; /etc/asterisk/voicemail.conf
[general]
format=wav
serveremail=asterisk@pbx.example.com
attach=yes
mailcmd=/usr/local/bin/mail-to-file
maxsecs=60
minsecs=2
$ asterisk -rx 'module reload app_voicemail.so'
Module 'app_voicemail.so' reloaded successfully.
```

alice が bob のメールボックスにメッセージを残すと、通知のメールが作られる。

```console
$ bash -c "grep -aE '^(From|To|Subject|X-Asterisk-CallerID|Content-Type|Content-Description)' /tmp/last-mail.txt"
From: Asterisk PBX <asterisk@pbx.example.com>
To: "Bob" <bob@example.com>
Subject: [PBX]: New message 1 in mailbox 200
X-Asterisk-CallerID: alice
Content-Type: multipart/mixed; boundary="----voicemail_120054627255828599"
Content-Type: text/plain; charset=ISO-8859-1
Content-Type: audio/x-wav; name="msg0000.wav"
Content-Description: Voicemail sound attachment.
$ bash -c "sed -n '/^Dear/,/Thanks/p' /tmp/last-mail.txt"
Dear Bob:

	Just wanted to let you know you were just left a 0:04 long message (number 1)
in mailbox 200 from alice, on Monday, December 07, 2026 at 01:14:36 PM so you might
want to check it when you get a chance.  Thanks!
```

差出人は `serveremail` の値、宛先はメールボックスに書いたメールアドレスである。本文には、メッセージの長さ（`0:04`）、メールボックス、かけた人、受信時刻が入る。`attach=yes` なので、録音が `msg0000.wav` の名前で、base64 で符号化された添付ファイルになっている（`Content-Type: audio/x-wav`）。

件名と本文は、`emailsubject` と `emailbody` で変えられる。`${VM_NAME}`、`${VM_DUR}`、`${VM_CALLERID}` のような変数を、本文に使える。

メールで通知してから、メールボックスの録音を残すか、消すかはメールボックスの設定で決まる。メールで受け取ったあとも、電話機で聞くまで、録音は `INBOX` に残る。

## 録音の保存先

既定では、録音は、`/var/spool/asterisk/voicemail` の下のファイルとして保存される（ファイルシステムへの保存）。大きな PBX や、複数の Asterisk で共有するときは、保存先を替えられる。

| 保存先 | 内容 |
|---|---|
| ファイルシステム | 既定。`/var/spool/asterisk/voicemail/<コンテキスト>/<番号>/` |
| IMAP | メールサーバー（IMAP）のメールボックスに保存する。メールの受信箱で、録音を聞ける |
| データベース（ODBC） | データベースの表に、録音を保存する |

IMAP と ODBC の保存先は `app_voicemail` の別のモジュール（`app_voicemail_imap`、`app_voicemail_odbc`）で、ビルドのときに選ぶ。サンプルの `modules.conf` はこの二つを `noload` にしている（[「モジュール: 機能を足し引きする単位」](../architecture/modules.md)）。本書の環境はどちらもビルドしていないので、動かして確かめていない。

録音のファイルは、通話の内容を含むので、保存先のディレクトリは、`asterisk` ユーザー以外が読めないようにする。
