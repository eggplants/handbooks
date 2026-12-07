# 外線発信と着信

トランクがつながった。次は内線から外へかけるときの番号の書き方と、外からかかってきた電話をどの内線に鳴らすかを決める。

## ダイヤルプランを書く

内線と外線を、別のコンテキストに分ける。内線の電話機から来た電話は `[internal]`、事業者から来た電話は `[from-itsp]` で処理される（`pjsip.conf` の `endpoint` の `context` で決めた）。

```ini
; /etc/asterisk/extensions.conf
[internal]
exten => 100,1,Dial(PJSIP/alice,30)
exten => 200,1,Dial(PJSIP/bob,30)
exten => 300,1,Dial(PJSIP/carol,30)
exten => _0XXXXXXX,1,Dial(PJSIP/${EXTEN:1}@itsp,8)
 same => n,NoOp(DIALSTATUS=${DIALSTATUS})
 same => n,Hangup()

[from-itsp]
exten => 5550100,1,Dial(PJSIP/alice&PJSIP/bob,30)
 same => n,Hangup()
exten => _X.,1,NoOp(未知の番号 ${EXTEN})
 same => n,Hangup()
```

## 外へかける: 頭の `0` で外線を選ぶ

内線の番号は三桁（`100`、`200`、`300`）で、外線へ出るときは、頭に `0` を付けて、続けて相手の番号（七桁）を押す、という運用にする。`_0XXXXXXX` は、`0` に続く七桁に当てはまるパターンで、`${EXTEN:1}` で頭の `0` を落として、事業者へ渡す。[「パターンマッチング」](../dialplan/patterns.md)で書いた `${EXTEN:1}` の使いどころである。

alice が `05550123` に発信する。

```console
$ grep -E 'Executing|answered' /var/log/asterisk/full
[Dec  7 13:05:07] VERBOSE[52822][C-00000001] pbx.c: Executing [05550123@internal:1] Dial("PJSIP/alice-00000000", "PJSIP/5550123@itsp,8") in new stack
[Dec  7 13:05:07] VERBOSE[52822][C-00000001] app_dial.c: PJSIP/itsp-00000001 answered PJSIP/alice-00000000
$ grep -E 'NoOp' /var/log/asterisk/full
[Dec  7 13:05:07] VERBOSE[28512][C-00000001] pbx.c: Executing [5550123@from-acme:1] NoOp("PJSIP/acme-00000000", "acme から 5550123、発信者は acme") in new stack
```

事業者の側には、頭の `0` のない `5550123` が届いている。**番号の型を絞っておくと、桁数の違う番号は、そもそも外線へ出ない。** たとえば、`0123` のように桁の足りない番号は、`_0XXXXXXX` に当てはまらず、`extension not found` で拒否される。外線へ出る型を広く（`_0.` のように）書くと、押し間違いの番号まで事業者へ送られて、課金されることがある。

## 外からかかってくる: 番号で内線を決める

事業者は着信の宛先の番号（DID）を、`INVITE` の宛先に入れてくる。`[from-itsp]` のエクステンはその番号で書く。`5550100` に着信したら、alice と bob の二人を同時に鳴らす。

事業者の側から、`5550100` へ発信する。

```console
$ asterisk -rx 'channel originate PJSIP/5550100@acme application Playback hello-world'
```

```console
$ grep -E 'Executing|ringing|answered' /var/log/asterisk/full
[Dec  7 13:05:12] VERBOSE[52837][C-00000002] pbx.c: Executing [5550100@from-itsp:1] Dial("PJSIP/itsp-00000002", "PJSIP/alice&PJSIP/bob,30") in new stack
[Dec  7 13:05:12] VERBOSE[52837][C-00000002] app_dial.c: PJSIP/alice-00000003 is ringing
[Dec  7 13:05:12] VERBOSE[52837][C-00000002] app_dial.c: PJSIP/bob-00000004 is ringing
[Dec  7 13:05:12] VERBOSE[52837][C-00000002] app_dial.c: PJSIP/alice-00000003 answered PJSIP/itsp-00000002
```

`[5550100@from-itsp:1]` で `Dial()` が実行され、alice と bob が同時に呼び出された。alice の電話機が自動で応答し、事業者の側の `Playback` が alice に聞こえる。

## 知らない番号へかかってきたとき

契約していない番号や、番号の書き違いの着信は、`_X.` の行が受ける。ここでは、ログを残して切る。

```console
$ asterisk -rx 'channel originate PJSIP/5550999@acme application Wait 3'
```

```console
$ grep -E 'NoOp|Hangup' /var/log/asterisk/full
[Dec  7 13:05:15] VERBOSE[52851][C-00000003] pbx.c: Executing [5550999@from-itsp:1] NoOp("PJSIP/itsp-00000005", "未知の番号 5550999") in new stack
[Dec  7 13:05:15] VERBOSE[52851][C-00000003] pbx.c: Executing [5550999@from-itsp:2] Hangup("PJSIP/itsp-00000005", "") in new stack
```

`_X.` がなければ、`extension not found` のログが残って、通話が拒否される。ログに残すだけでなく、案内の音声を流す運用もある。

## 事業者が応答しないとき

事業者のサーバーが止まっていたら、発信はどうなるか。`itsp` を止めて、もう一度かける。

```console
$ grep -E 'Executing|NOTICE|WARNING' /var/log/asterisk/full
[Dec  7 13:06:24] VERBOSE[53038][C-00000001] pbx.c: Executing [05550123@internal:1] Dial("PJSIP/alice-00000000", "PJSIP/5550123@itsp,8") in new stack
[Dec  7 13:06:32] VERBOSE[53038][C-00000001] pbx.c: Executing [05550123@internal:2] NoOp("PJSIP/alice-00000000", "DIALSTATUS=NOANSWER") in new stack
[Dec  7 13:06:32] VERBOSE[53038][C-00000001] pbx.c: Executing [05550123@internal:3] Hangup("PJSIP/alice-00000000", "") in new stack
```

`Dial()` は 8 秒待って、`DIALSTATUS=NOANSWER` で戻った。**事業者から返事が来ないとき、`Dial()` は `CHANUNAVAIL` ではなく `NOANSWER` を返す。** 事業者のサーバーが止まっているか、ネットワークが切れているかを、`NOANSWER`（相手が出なかった）と見分けられない。`pjsip show registrations` で、登録の状態を確かめる。しばらくすると、登録の更新にも失敗して、`full` ログに `No response received from ... on registration attempt` と出る。

## 発信者番号

事業者へ送る発信者番号は、`endpoint` の `callerid` や、ダイヤルプランの `Set(CALLERID(num)=番号)` で変えられる。ただし、事業者が受け付ける発信者番号は、契約で決まっている。契約と違う番号を送ると、通話が拒否されたり、番号が書き換えられたりする。事業者の指定する書き方（`From` ヘッダー、`P-Asserted-Identity` ヘッダー）に従う。本書の事業者役はこの制限を持たないので、動かして確かめていない。
