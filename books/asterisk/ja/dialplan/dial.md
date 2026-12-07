# `Dial()`: 内線に電話をかける

これまで `Dial(PJSIP/bob,30)` と書いてきた。呼び出した相手が出なかったら、どうなるのか。内線が存在しなかったら、どうなるのか。そして、二人同時に鳴らすには、どう書くのか。

## 書式と呼び出しの結果

```text
Dial(宛先[&宛先...],タイムアウト,オプション)
```

宛先は `PJSIP/bob` のように、チャンネルの種類と内線の名前を `/` でつなぐ。タイムアウトは呼び出しを続ける秒数で、省くと、相手が出るか、拒否するまで続く。

`Dial()` は、呼び出しが終わると、結果をチャンネル変数 `${DIALSTATUS}` に入れて、次の行へ進む。値は次のとおりである。

| `DIALSTATUS` | 意味 |
|---|---|
| `ANSWER` | 相手が応答し、通話が終わった |
| `NOANSWER` | 相手が応答しなかった |
| `BUSY` | 相手が話し中だった。相手の電話機が、話し中と返したとき |
| `CHANUNAVAIL` | 相手の内線は存在するが、いま到達できない（登録されていない）。または、存在しない宛先を呼び出した |
| `CONGESTION` | 経路が混み合っているか、相手から応答がない |
| `CANCEL` | 呼び出しの途中で、かけた側が切った |

次のダイヤルプランで、結果を確かめる。

```ini
; /etc/asterisk/extensions.conf
[internal]
exten => 200,1,Dial(PJSIP/bob,6)
 same => n,NoOp(DIALSTATUS=${DIALSTATUS})
 same => n,Hangup()

exten => 999,1,Dial(PJSIP/nobody,6)
 same => n,NoOp(DIALSTATUS=${DIALSTATUS})
 same => n,Hangup()
```

### 相手が出なかったとき

bob の電話機は鳴るが、誰も応答しない。

```console
$ grep -E 'Dial|ringing|DIALSTATUS' /var/log/asterisk/full
[Dec  7 12:57:57] VERBOSE[51005][C-00000001] pbx.c: Executing [200@internal:1] Dial("PJSIP/alice-00000000", "PJSIP/bob,6") in new stack
[Dec  7 12:57:57] VERBOSE[51005][C-00000001] app_dial.c: PJSIP/bob-00000001 is ringing
[Dec  7 12:58:03] VERBOSE[51005][C-00000001] pbx.c: Executing [200@internal:2] NoOp("PJSIP/alice-00000000", "DIALSTATUS=NOANSWER") in new stack
```

`Dial()` は 6 秒で呼び出しをやめ、`DIALSTATUS` が `NOANSWER` になった。

### 存在しない内線を呼んだとき

```console
$ grep -E 'Dial|NOTICE|DIALSTATUS' /var/log/asterisk/full
[Dec  7 12:58:07] VERBOSE[51020][C-00000002] pbx.c: Executing [999@internal:1] Dial("PJSIP/alice-00000002", "PJSIP/nobody,6") in new stack
[Dec  7 12:58:07] NOTICE[51020][C-00000002] app_dial.c: Unable to create channel of type 'PJSIP' (cause 3 - No route to destination)
[Dec  7 12:58:07] VERBOSE[51020][C-00000002] pbx.c: Executing [999@internal:2] NoOp("PJSIP/alice-00000002", "DIALSTATUS=CHANUNAVAIL") in new stack
```

`PJSIP/nobody` に当たる `endpoint` がないので、チャンネルを作れず、すぐに `CHANUNAVAIL` になった。`endpoint` はあるが電話機が登録していないときも、同じ結果になる。**宛先の綴りを間違えても、同じ `CHANUNAVAIL` になる。** 発信が失敗するときは、まず `pjsip show endpoints` で、宛先の名前と状態を確かめる。

## `&`: 複数の内線を同時に鳴らす

宛先を `&` でつなぐと、すべてを同時に呼び出し、最初に応答した一台につなぐ。ほかは、その時点で呼び出しが止まる。

```ini

exten => 400,1,Dial(PJSIP/bob&PJSIP/carol,15)
 same => n,NoOp(DIALSTATUS=${DIALSTATUS})
 same => n,Hangup()
```

```console
$ asterisk -rx 'core show channels'
Channel                                                          Location                         State   Application(Data)
PJSIP/alice-00000003                                             400@internal:1                   Ring    Dial(PJSIP/bob&PJSIP/carol,15)
PJSIP/bob-00000004                                               400@internal:1                   Ringing AppDial((Outgoing Line))
PJSIP/carol-00000005                                             400@internal:1                   Ringing AppDial((Outgoing Line))
3 active channels
1 active call
3 calls processed
```

alice のチャンネルのほかに、bob と carol へ向かうチャンネルが一つずつあり、どちらも `Ringing` である。carol が応答する。

```console
$ asterisk -rx 'core show channels'
Channel                                                          Location                         State   Application(Data)
PJSIP/alice-00000003                                             400@internal:1                   Up      Dial(PJSIP/bob&PJSIP/carol,15)
PJSIP/carol-00000005                                             (None)                           Up      AppDial((Outgoing Line))
2 active channels
1 active call
3 calls processed
$ grep -E 'ringing|answered' /var/log/asterisk/full
[Dec  7 12:58:09] VERBOSE[51049][C-00000003] app_dial.c: PJSIP/bob-00000004 is ringing
[Dec  7 12:58:09] VERBOSE[51049][C-00000003] app_dial.c: PJSIP/carol-00000005 is ringing
[Dec  7 12:58:12] VERBOSE[51049][C-00000003] app_dial.c: PJSIP/carol-00000005 answered PJSIP/alice-00000003
```

carol が応答した時点で、bob へ向かうチャンネルは消えた。複数の内線に着信を同時に鳴らす、リンググループの基本形である。

## 順に呼び出す

`Dial()` を続けて書くと、前の `Dial()` が終わってから、次を呼び出す。bob を 4 秒鳴らして、出なければ carol を鳴らす。

```ini

exten => 500,1,Dial(PJSIP/bob,4)
 same => n,Dial(PJSIP/carol,15)
 same => n,Hangup()
```

```console
$ grep -E 'Executing|ringing|answered' /var/log/asterisk/full
[Dec  7 12:58:15] VERBOSE[51094][C-00000004] pbx.c: Executing [500@internal:1] Dial("PJSIP/alice-00000006", "PJSIP/bob,4") in new stack
[Dec  7 12:58:15] VERBOSE[51094][C-00000004] app_dial.c: PJSIP/bob-00000007 is ringing
[Dec  7 12:58:19] VERBOSE[51094][C-00000004] pbx.c: Executing [500@internal:2] Dial("PJSIP/alice-00000006", "PJSIP/carol,15") in new stack
[Dec  7 12:58:19] VERBOSE[51094][C-00000004] app_dial.c: PJSIP/carol-00000008 is ringing
[Dec  7 12:58:22] VERBOSE[51094][C-00000004] app_dial.c: PJSIP/carol-00000008 answered PJSIP/alice-00000006
```

bob が 4 秒で出なかったので、2 行目の `Dial()` が carol を呼び出し、carol が応答した。

**`Dial()` の次の行は、相手が応答して通話が終わったあとにも実行される。** 呼び出された側が先に切ると、かけた側はまだ電話をつないだままなので、上の例では続けて carol を呼び出してしまう。通話が終わったら次へ進まずに切りたいときは、`DIALSTATUS` を調べて分岐する（[「`GotoIf()` と `GotoIfTime()`: 条件で分岐する」](../dialplan-advanced/branching.md)）。

## オプション

第三引数にオプションを並べると、`Dial()` の動作を変えられる。通話中の転送や録音の機能を呼び出した側に許すオプション、通話の長さを制限するオプション、呼び出す前後にサブルーチンを実行するオプションなどがある。全部の一覧は `core show application Dial` に出る。

```console
$ asterisk -rx 'core show application Dial' | sed -n 1,12p

  -= Info about Application 'Dial' =-

[Synopsis]
Attempt to connect to another device or endpoint and bridge the call.

[Provided By]
app_dial

[Since]
0.1.0
```
