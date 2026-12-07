# `Local` チャンネル: 一つの呼び出しを二つに分ける

「100 番を鳴らすと、ダイヤルプランで決めた複数の内線を、順に呼び出す」という、一つの番号にまとめた呼び出しの仕組みを、`Dial()` の宛先にしたい。`Dial()` の宛先に書けるのは、チャンネルである。ダイヤルプランのエクステンを、チャンネルのように呼び出すために、`Local` チャンネルがある。

## `Local/エクステン@コンテキスト`

`Dial(Local/841@internal)` は、`[internal]` の `841` を、電話機のように呼び出す。呼び出すと、`Local` チャンネルは、二つに分かれる（`;1` と `;2`）。`;2` の側が、ダイヤルプランの `841` を実行し、`;1` の側が、かけてきた側と、結びつく。

```ini
; /etc/asterisk/extensions.conf
[internal]
exten => 840,1,Dial(Local/841@internal/n,20)
 same => n,Hangup()
exten => 841,1,NoOp(Local の向こう側で ${EXTEN} を実行)
 same => n,Answer()
 same => n,Wait(20)
```

```console
$ asterisk -rx 'core show channels'
Channel                                                          Location                         State   Application(Data)
Local/841@internal-00000000;2                                    841@internal:3                   Up      Wait(20)
Local/841@internal-00000000;1                                    (None)                           Up      AppDial((Outgoing Line))
PJSIP/alice-00000000                                             840@internal:1                   Up      Dial(Local/841@internal/n,20)
3 active channels
2 active calls
2 calls processed
```

alice のチャンネルのほかに、`Local/841@internal-…;1` と `;2` の二つがある。`;2` の側がダイヤルプランの `841` の `Wait(20)` を実行している。`;1` は、alice の `Dial()` の相手である。つまり、alice の通話は `Local` の二つのチャンネルを経て、ダイヤルプランの一つのエクステンにつながっている。

## 最適化と `/n`

`Local` チャンネルの中で、さらに `Dial(PJSIP/bob)` を実行すると、`;2` が bob と通話する。通話が始まったあとの `Local` の二つのチャンネルは、間に挟まっているだけで役に立たない。Asterisk は、通話が始まると、既定で、この二つを取り除いて、alice と bob を直接つなぐ（最適化）。

```ini
; /etc/asterisk/extensions.conf
[internal]
exten => 200,1,Dial(PJSIP/bob,20)
exten => 850,1,Dial(Local/200@internal,20)
exten => 851,1,Dial(Local/200@internal/n,20)
```

```console
$ asterisk -rx 'core show channels'
Channel                                                          Location                         State   Application(Data)
PJSIP/alice-00000001                                             850@internal:1                   Up      Dial(Local/200@internal,20)
PJSIP/bob-00000002                                               (None)                           Up      AppDial((Outgoing Line))
2 active channels
1 active call
4 calls processed
```

`850` は、最適化された状態で、`Local` のチャンネルが消えて、alice と bob の二つだけが残っている。`Dial()` の宛先に `/n` を付けると、最適化が止まる。

```console
$ asterisk -rx 'core show channels'
Channel                                                          Location                         State   Application(Data)
Local/200@internal-00000002;2                                    200@internal:1                   Up      Dial(PJSIP/bob,20)
Local/200@internal-00000002;1                                    (None)                           Up      AppDial((Outgoing Line))
PJSIP/alice-00000003                                             851@internal:1                   Up      Dial(Local/200@internal/n,20)
PJSIP/bob-00000004                                               (None)                           Up      AppDial((Outgoing Line))
4 active channels
2 active calls
6 calls processed
```

`851` では、`Local` の二つを含めて、四つのチャンネルが残った。`;2` の側のダイヤルプランが通話の最後まで動き続ける。通話の最後に何かの処理（記録や、後始末）を行いたいなら、`/n` を付けて、`Local` を残す。

## 使いどころ

- 複数のエクステンを、一つの宛先として、`Dial()` に並べる（`Dial(Local/100@a&Local/200@b)`）。
- 外から電話を発信させる（`channel originate Local/...`、コールファイル、AMI の `Originate`）。呼び出す相手を、ダイヤルプランで決めさせるために、`Local` を使う（[「コールファイルと AMI」](../ami/README.md)）。
- キューのメンバーに、ダイヤルプランで処理を挟む（[「キューの調整」](../queues/advanced.md)）。
