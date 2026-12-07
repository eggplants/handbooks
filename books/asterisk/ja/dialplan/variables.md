# 変数

ダイヤルプランで「かけてきた人の番号を、案内の途中で使いたい」「会社名を一箇所に書いておきたい」と思ったら、変数を使う。変数は `${名前}` と書いて参照すると、その値に置き換わる。

## チャンネル変数: `Set()`

`Set(名前=値)` で、そのチャンネルの変数に値を入れる。値は、通話が終わるまで、そのチャンネルの中だけで有効である。

```ini
; /etc/asterisk/extensions.conf
[globals]
COMPANY=Acme

[internal]
exten => 700,1,Answer()
 same => n,Set(greeting=Hello)
 same => n,NoOp(${greeting} ${COMPANY} ${EXTEN} ${CALLERID(num)} ${CHANNEL})
 same => n,Wait(10)
```

```console
$ grep NoOp /var/log/asterisk/full
[Dec  7 12:59:11] VERBOSE[51309][C-00000001] pbx.c: Executing [700@internal:3] NoOp("PJSIP/alice-00000000", "Hello Acme 700 alice PJSIP/alice-00000000") in new stack
```

`${greeting}` は `Hello`、`${COMPANY}` は `[globals]` に書いた `Acme`、`${EXTEN}` は、ダイヤルされた番号の `700` に置き換わった。`${CALLERID(num)}` は、かけてきた人の番号で、alice の内線の名前（`alice`）である。`${CHANNEL}` は、このチャンネルの名前である。

`${EXTEN}` と `${CHANNEL}` のように、Asterisk があらかじめ用意している変数を、組み込み変数と呼ぶ。`CALLERID(num)` は、変数ではなく関数で、括弧の中の名前で、取り出す項目を指定する（[「式とダイヤルプラン関数」](../dialplan-advanced/expressions.md)）。

通話中のチャンネルが持つ変数は、`core show channel` で見られる。

```console
$ asterisk -rx 'core show channel PJSIP/alice-00000000' | sed -n '/Variables:/,/CDR Variables/p' | grep -v 'CDR Variables'
      Variables:
greeting=Hello
SIPDOMAIN=192.168.50.10
```

`greeting=Hello` が、このチャンネルの変数として入っている。

## グローバル変数

`[globals]` に書いた変数はどのチャンネルからも同じ値で参照できる。ダイヤルプランの中で値を変えるには、`Set(GLOBAL(名前)=値)` を使う。会社名や、よく変わる外線の番号のように、ダイヤルプランの複数の場所で使う値は、グローバル変数にして一箇所に書く。

## `__`: 呼び出した先のチャンネルへ引き継ぐ

`Set(名前=値)` の変数は、`Dial()` で作られる相手側のチャンネルには引き継がれない。引き継ぎたいときは、名前の前に `_`（一つ）または `__`（二つ）を付ける。一つなら、いまのチャンネルから直接作られるチャンネルにだけ、二つなら、そのチャンネルと、そこから先に作られるすべてのチャンネルに、引き継がれる。

```ini

exten => 701,1,Set(local=1)
 same => n,Set(__badge=staff)
 same => n,Dial(PJSIP/bob,20)
```

```console
$ bash -c "for c in PJSIP/alice-00000001 PJSIP/bob-00000002; do echo \"== \$c\"; asterisk -rx \"core show channel \$c\" | grep -E '^(badge|local)='; done"
== PJSIP/alice-00000001
badge=staff
local=1
== PJSIP/bob-00000002
badge=staff
```

`badge` は、alice のチャンネルにも、`Dial()` が作った bob 側のチャンネルにもある。`local` は、alice のチャンネルにだけある。電話をかけた人の情報を、`Dial()` の先でも使いたいときに、`__` が使える。
