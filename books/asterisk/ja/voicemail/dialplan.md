# `VoiceMail()` と `VoiceMailMain()`: 留守番電話を使う

メールボックスを作っても、電話が応答しなかったときにそこへつなぐダイヤルプランと、メッセージを聞く入口がなければ、使えない。

## 応答がないときに録音する

`Dial()` が応答なしで戻ってきたら、次の行の `VoiceMail()` を実行する。

```ini
; /etc/asterisk/extensions.conf
[internal]
exten => 100,1,Dial(PJSIP/alice,10)
 same => n,VoiceMail(100@default,u)
 same => n,Hangup()
exten => 200,1,Dial(PJSIP/bob,6)
 same => n,VoiceMail(200@default,u)
 same => n,Hangup()
exten => *98,1,VoiceMailMain(@default)
 same => n,Hangup()
```

`VoiceMail(200@default,u)` は、`default` コンテキストのメールボックス `200` に、メッセージを残させる。第二引数のオプション `u` は「ただいま電話に出られません」という案内（`unavailable`）を流す。`b` なら「話し中です」の案内（`busy`）、`s` なら、メッセージの残し方の案内（`vm-intro`）を飛ばす。

alice が `200` に電話をかける。bob は応答しない。6 秒で呼び出しがやみ、録音の案内が流れる。alice は案内のあと数秒、声を送って、電話を切る。

```console
$ grep -E 'Executing|Recording|vm-' /var/log/asterisk/full
[Dec  7 13:10:35] VERBOSE[54065][C-00000001] pbx.c: Executing [200@internal:1] Dial("PJSIP/alice-00000000", "PJSIP/bob,6") in new stack
[Dec  7 13:10:41] VERBOSE[54065][C-00000001] pbx.c: Executing [200@internal:2] VoiceMail("PJSIP/alice-00000000", "200@default,u") in new stack
[Dec  7 13:10:41] VERBOSE[54065][C-00000001] file.c: <PJSIP/alice-00000000> Playing 'vm-theperson.ulaw' (language 'en')
[Dec  7 13:10:46] VERBOSE[54065][C-00000001] file.c: <PJSIP/alice-00000000> Playing 'vm-isunavail.ulaw' (language 'en')
[Dec  7 13:10:47] VERBOSE[54065][C-00000001] file.c: <PJSIP/alice-00000000> Playing 'vm-intro.ulaw' (language 'en')
[Dec  7 13:10:53] VERBOSE[54065][C-00000001] app_voicemail.c: Recording the message
$ asterisk -rx 'voicemail show users'
Context    Mbox  User                      Zone       NewMsg
default    100   Alice                                     0
default    200   Bob                                       1
default    300   Carol                                     0
3 voicemail users configured.
```

`VoiceMail()` は、`vm-isunavail`（出られません）と `vm-intro`（発信音のあとにメッセージを残してください）を流し、ビープ音のあとで `Recording the message` と出て録音が始まった。録音は、かけた人が電話を切ると終わる。bob のメールボックス `200` の新着が 1 になった。

```console
$ ls -l /var/spool/asterisk/voicemail/default/200/INBOX
total 40
-rw-rw-rw- 1 asterisk asterisk   271 Dec  7 13:10 msg0000.txt
-rw-r--r-- 1 asterisk asterisk 34604 Dec  7 13:10 msg0000.wav
$ cat /var/spool/asterisk/voicemail/default/200/INBOX/msg0000.txt
;
; Message Information file
;
[message]
origmailbox=200
context=internal
exten=200
rdnis=unknown
priority=2
callerchan=PJSIP/alice-00000000
callerid=alice
origdate=Mon Dec  7 04:10:53 AM UTC 2026
origtime=1796616653
category=
msg_id=1796616653-00000000
flag=
duration=2
```

録音は `INBOX` の下に、音声ファイル（`msg0000.wav`）と、情報のファイル（`msg0000.txt`）の二つで保存される。情報のファイルにはかけた人の番号（`callerid`）、かかってきた時刻（`origdate`、`origtime`）、長さ（`duration`、秒）が入る。`origdate` は UTC（協定世界時）で書かれる。メールボックスの下には `INBOX`（新着）のほかに、聞いたあとのメッセージを入れる `Old` などのフォルダーがある。

`msg0000.txt` だけが `-rw-rw-rw-` なのは、ボイスメールのモジュールが `umask` に関わらず、情報のファイルの権限を 0666 にするためである（ソースの `VOICEMAIL_FILE_MODE`）。`msg0000.wav` は `umask` に従って `-rw-r--r--` になる。

## MWI: 電話機のランプを点ける

電話機の画面や、ランプにメッセージの数を出させる機能を MWI（Message Waiting Indication）と呼ぶ。MWI の方式は二つあり、`pjsip.conf` の書き場所が違う。

| 方式 | 書く場所 | 内容 |
|---|---|---|
| 購読（solicited） | `aor` の `mailboxes` | 電話機が `SUBSCRIBE` で購読を申し込み、Asterisk が `NOTIFY` で知らせる |
| 通知のみ（unsolicited） | `endpoint` の `mailboxes` | 電話機が購読しなくても、Asterisk が `NOTIFY` を送る |

**同じ内線で、`endpoint` と `aor` の両方に `mailboxes` を書いてはならない。** 両方に書くと、電話機の購読が `500 Server Internal Error` で拒否される。Asterisk のログ（debug）には、`Endpoint 'bob' already configured for unsolicited MWI ... Denying MWI subscription` と出る。電話機が購読する場合は、`aor` だけに書く。

bob の電話機は購読する方式である。`aor` に `mailboxes` を書く。

```console
$ sed -i '/^\[bob\](aor-phone)/a mailboxes=200@default' /etc/asterisk/pjsip.conf
$ asterisk -rx 'module reload res_pjsip.so'
Module 'res_pjsip.so' reloaded successfully.
```

電話機が購読すると、Asterisk は、メールボックスの状態を `NOTIFY` で電話機へ送る。電話機の側のログで確かめる（bob の電話機は、新着が 1 件ある状態である）。

```console
$ bash -c "grep -A2 'MWI for' /var/log/baresip.log | tail -n 3"
----- MWI for sip:bob@192.168.50.10 -----
Messages-Waiting: yes
Voice-Message: 1/0 (0/0)
```

`Messages-Waiting: yes` が、新着があることを、`Voice-Message: 1/0` が、新着 1 件、既読 0 件を示す。

## メッセージを聞く: `VoiceMailMain()`

`*98` に電話すると、`VoiceMailMain(@default)` が動く。メールボックスの番号とパスワードを、電話機のボタンで入力させる。

```console
$ grep -E 'Executing|Playing' /var/log/asterisk/full | sed -n '1,4p;/msg0000/p'
[Dec  7 13:11:04] VERBOSE[54114][C-00000002] pbx.c: Executing [*98@internal:1] VoiceMailMain("PJSIP/bob-00000002", "@default") in new stack
[Dec  7 13:11:04] VERBOSE[54114][C-00000002] file.c: <PJSIP/bob-00000002> Playing 'vm-login.ulaw' (language 'en')
[Dec  7 13:11:08] VERBOSE[54114][C-00000002] file.c: <PJSIP/bob-00000002> Playing 'vm-password.ulaw' (language 'en')
[Dec  7 13:11:12] VERBOSE[54114][C-00000002] file.c: <PJSIP/bob-00000002> Playing 'vm-youhave.ulaw' (language 'en')
[Dec  7 13:11:25] VERBOSE[54114][C-00000002] file.c: <PJSIP/bob-00000002> Playing '/var/spool/asterisk/voicemail/default/200/INBOX/msg0000.slin' (language 'en')
```

bob がメールボックス `200`（番号のあとに `#`）とパスワード `1234`（同じく `#`）を入力すると、「新着が 1 件あります」と案内される。`1` を押すと新着を聞く。ログの最後の行は保存してある `msg0000` を再生したことを示す。

聞いたあとの案内（`vm-advopts` など）で、操作のボタンが読み上げられる。ここでは `7` を押して、メッセージを削除する。

```console
$ asterisk -rx 'voicemail show users' | head -n 4
Context    Mbox  User                      Zone       NewMsg
default    100   Alice                                     0
default    200   Bob                                       0
default    300   Carol                                     0
$ ls /var/spool/asterisk/voicemail/default/200/INBOX
$ grep -E 'Messages-Waiting' /var/log/baresip.log | tail -n 1
Messages-Waiting: no
```

新着が 0 になり、`INBOX` が空になり、電話機のランプも消えた（`Messages-Waiting: no`）。

**メールボックスのパスワードは既定では `1234` のような単純な値で、電話機のボタンで総当たりされる。** ボイスメールの入口（`*98`）は、外線からも到達できるように作ることが多い。外から呼べる入口には強いパスワード（桁数の多い数字）を設定する。

## 自分のメールボックスへ直接入る

`VoiceMailMain(@default)` は、メールボックスの番号を入力させる。内線の持ち主が自分の電話機から呼ぶときに、番号の入力を省くには、`VoiceMailMain(200@default)` のように、メールボックスを指定して、パスワードだけを入力させる。`s` オプションを付けると、パスワードの確認も省く。パスワードの確認を省く設定は、電話機を持ち主以外が使える環境では危険なので、使うなら、内線の電話機だけが入れるコンテキストに限る。
