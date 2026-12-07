# 最初の通話

alice と bob の電話機が登録できた。次は alice から bob を鳴らす。そのためには、alice がダイヤルした番号を、Asterisk が受けて処理する手順（ダイヤルプラン）が要る。ここでは、動かすのに必要な最小限だけを書く。書き方の説明は[「ダイヤルプランの基礎」](../dialplan/README.md)の章で行う。

## 内線番号を割り当てる

```ini
; /etc/asterisk/extensions.conf
[internal]
exten => 100,1,Dial(PJSIP/alice,30)
exten => 200,1,Dial(PJSIP/bob,30)
exten => 600,1,Answer()
 same => n,Playback(hello-world)
 same => n,Hangup()
```

`[internal]` は、`pjsip.conf` の `endpoint` に書いた `context=internal` と同じ名前である。alice の電話機からかかってきた電話は、ここから処理される。`exten => 200,1,Dial(PJSIP/bob,30)` は、「200 がダイヤルされたら、`PJSIP/bob`（bob の内線）へ最長 30 秒呼び出す」という意味である。`600` は、応答して英語の音声（`hello-world`）を流し、切る。

ダイヤルプランだけを読み直すには、`dialplan reload` を使う。

```console
$ asterisk -rx 'dialplan reload'
Dialplan reloaded.
$ asterisk -rx 'dialplan show internal'
[ Context 'internal' created by 'pbx_config' ]
  '100' =>          1. Dial(PJSIP/alice,30)                       [extensions.conf:3]
  '200' =>          1. Dial(PJSIP/bob,30)                         [extensions.conf:4]
  '600' =>          1. Answer()                                   [extensions.conf:5]
                    2. Playback(hello-world)                      [extensions.conf:6]
                    3. Hangup()                                   [extensions.conf:7]

-= 3 extensions (5 priorities) in 1 context. =-
```

## alice が bob を呼ぶ

alice の電話機で `200` に発信する。bob の電話機が鳴りはじめた状態の Asterisk を見る。

```console
$ asterisk -rx 'core show channels'
Channel                                                          Location                         State   Application(Data)
PJSIP/alice-00000000                                             200@internal:1                   Ring    Dial(PJSIP/bob,30)
PJSIP/bob-00000001                                               200@internal:1                   Ringing AppDial((Outgoing Line))
2 active channels
1 active call
1 call processed
```

チャンネルが二つある。一つは alice の電話機とつながるチャンネル（`PJSIP/alice-00000000`）で、ダイヤルプランの `200@internal:1`（コンテキスト `internal` の `200` の優先順位 1）を実行している。もう一つは、Asterisk が bob へ発信するために作ったチャンネル（`PJSIP/bob-00000001`）で、`Ringing`（呼び出し中）である。チャンネルの名前の末尾の数字は、Asterisk が起動してから作ったチャンネルの通し番号である。

bob が電話に出る（応答する）と、二つのチャンネルがブリッジに入る。

```console
$ asterisk -rx 'core show channels'
Channel                                                          Location                         State   Application(Data)
PJSIP/alice-00000000                                             200@internal:1                   Up      Dial(PJSIP/bob,30)
PJSIP/bob-00000001                                               (None)                           Up      AppDial((Outgoing Line))
2 active channels
1 active call
1 call processed
$ asterisk -rx 'bridge show all'
Bridge-ID                            Name                                 Chans Type            Technology      Duration
432e874b-5c22-43df-8870-1dff3b76582d <unknown>                                2 basic           native_rtp      00:00:02
$ asterisk -rx 'pjsip show channelstats'

                                             ...........Receive......... .........Transmit..........
 BridgeId ChannelId ........ UpTime.. Codec.   Count    Lost Pct  Jitter   Count    Lost Pct  Jitter RTT....
 ===========================================================================================================

 432e874b alice-00000000     00:00:04 ulaw        0       0    0   0.000      0       0    0   0.000   0.000
 432e874b bob-00000001       00:00:04 ulaw        0       0    0   0.000      0       0    0   0.000   0.000

Objects found: 2
```

二つのチャンネルが `Up`（通話中）になった。`bridge show all` には、二つのチャンネルが入ったブリッジが一つある。`Technology` の `native_rtp` は音声を取り出さずに RTP のまま橋渡しするブリッジの種類である。電話機どうしが音声を直接やり取りする場合と、Asterisk が RTP を転送する場合のどちらも `native_rtp` と表示されるので、この表示だけでは両者を見分けられない。

見分ける手がかりは `pjsip show channelstats` である。この表は、Asterisk が受け取った（`Receive`）パケットと、送り出した（`Transmit`）パケットの数を、チャンネルごとに示す。ここでは、通話が成立して数秒たつのに、`Count` が両方向とも 0 である。**音声のパケットが Asterisk を通っていないので、電話機どうしが直接やり取りしている。** `pjsip.conf` の `direct_media` が既定で有効なので、条件が合ったとき Asterisk は、応答のあとに、両方の電話機へ相手の音声の宛先を知らせる再 INVITE を送って、音声を直接つなぎ替える。ログを `verbose(4)` で取ると、`Remotely bridged 'PJSIP/alice-…' and 'PJSIP/bob-…' - media will flow directly between them` という行が出る。

通話を切る。

```console
$ asterisk -rx 'core show channels'
Channel                                                          Location                         State   Application(Data)
0 active channels
0 active calls
1 call processed
$ grep -E 'Executing|Called|is ringing|answered|hungup' /var/log/asterisk/full
[Dec  7 12:43:24] VERBOSE[47128][C-00000001] pbx.c: Executing [200@internal:1] Dial("PJSIP/alice-00000000", "PJSIP/bob,30") in new stack
[Dec  7 12:43:24] VERBOSE[47128][C-00000001] app_dial.c: Called PJSIP/bob
[Dec  7 12:43:24] VERBOSE[47128][C-00000001] app_dial.c: PJSIP/bob-00000001 is ringing
[Dec  7 12:43:26] VERBOSE[47128][C-00000001] app_dial.c: PJSIP/bob-00000001 answered PJSIP/alice-00000000
```

`full` ログには、ダイヤルプランの実行の様子が残る。どの番号で、どのアプリケーションがどの順に動いたのかが分かる。通話の不具合を調べるときの、最初の手がかりである。

## 音声を Asterisk 経由にする

電話機どうしが直接つながらない環境がある。NAT の内側と外側の電話機や、Asterisk で通話を録音する場合である。そのときは、`direct_media` を無効にして、音声を Asterisk 経由にする。

```console
$ sed -i '/^type=endpoint/a direct_media=no' /etc/asterisk/pjsip.conf
$ asterisk -rx 'module reload res_pjsip.so'
Module 'res_pjsip.so' reloaded successfully.
```

```console
$ asterisk -rx 'bridge show all'
Bridge-ID                            Name                                 Chans Type            Technology      Duration
eeb58625-8841-434a-beea-9f7aa7c114e9 <unknown>                                2 basic           native_rtp      00:00:03
$ asterisk -rx 'pjsip show channelstats'

                                             ...........Receive......... .........Transmit..........
 BridgeId ChannelId ........ UpTime.. Codec.   Count    Lost Pct  Jitter   Count    Lost Pct  Jitter RTT....
 ===========================================================================================================

 eeb58625 alice-00000002     00:00:06 ulaw      156       0    0   0.000    158       0    0   0.001   0.000
 eeb58625 bob-00000003       00:00:06 ulaw      158       0    0   0.000    156       0    0   0.001   0.000

Objects found: 2
```

`bridge show all` は、さきほどと同じ `native_rtp` のままである。一方、`Count` は 150 を超えた。alice の電話機から来た音声のパケットを Asterisk が受け取り、そのまま bob の側へ送り出している。ログには `Locally RTP bridged 'PJSIP/alice-…' and 'PJSIP/bob-…' in stack` と出る。コーデックの変換が要らないので、Asterisk は音声を取り出さずに、パケットを転送する。

## 英語の案内を再生する

`600` に発信すると、`hello-world` が再生される。電話機の側で音声が届いたことを確かめる最も簡単な方法である。

```console
$ grep -E 'Playing|Executing' /var/log/asterisk/full | tail -n 4
[Dec  7 12:43:37] VERBOSE[47201][C-00000003] pbx.c: Executing [600@internal:1] Answer("PJSIP/alice-00000004", "") in new stack
[Dec  7 12:43:37] VERBOSE[47201][C-00000003] pbx.c: Executing [600@internal:2] Playback("PJSIP/alice-00000004", "hello-world") in new stack
[Dec  7 12:43:37] VERBOSE[47201][C-00000003] file.c: <PJSIP/alice-00000004> Playing 'hello-world.ulaw' (language 'en')
[Dec  7 12:43:38] VERBOSE[47201][C-00000003] pbx.c: Executing [600@internal:3] Hangup("PJSIP/alice-00000004", "") in new stack
```
