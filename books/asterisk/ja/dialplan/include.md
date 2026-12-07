# `include`: コンテキストを組み合わせる

案内の `600` は全部の内線から使いたい。ただし、部署ごとにコンテキストを分けると、同じ `exten => 600,...` を、部署の数だけ書くことになる。共通の部分を別のコンテキストに書いて、`include` で取り込めば、一箇所に書くだけで済む。

## `include =>`: ほかのコンテキストを取り込む

```ini
; /etc/asterisk/extensions.conf
[services]
exten => 600,1,Answer()
 same => n,Playback(hello-world)
 same => n,Hangup()
exten => 601,1,NoOp(services の 601)

[internal]
include => services
exten => 200,1,Dial(PJSIP/bob,20)
exten => 601,1,NoOp(internal の 601)
```

`[internal]` に `include => services` と書くと、`[internal]` に入ってきた電話は、`[internal]` に番号がなければ、`[services]` の中から探される。

```console
$ asterisk -rx 'dialplan show internal'
[ Context 'internal' created by 'pbx_config' ]
  '200' =>          1. Dial(PJSIP/bob,20)                         [extensions.conf:10]
  '300' =>          hint: PJSIP/carol                             [res_pjsip_config_wizard]
                    1. Dial(PJSIP/carol)                          [res_pjsip_config_wizard]
  '601' =>          1. NoOp(internal の 601)                     [extensions.conf:11]
  Include =>        'services'                                    [pbx_config]

-= 3 extensions (4 priorities) in 1 context. =-
```

`Include => 'services'` の行が取り込んでいることを示す。取り込まれたコンテキストの番号は、`dialplan show internal` には展開されない。

## 探す順番

自分のコンテキストの番号が先に探され、見つからなければ、`include` で取り込んだコンテキストが、書いた順に探される。`601` は、`[internal]` と `[services]` の両方にある。

```console
$ grep -E 'Executing' /var/log/asterisk/full
[Dec  7 13:00:54] VERBOSE[51789][C-00000001] pbx.c: Executing [600@internal:1] Answer("PJSIP/alice-00000000", "") in new stack
[Dec  7 13:00:54] VERBOSE[51789][C-00000001] pbx.c: Executing [600@internal:2] Playback("PJSIP/alice-00000000", "hello-world") in new stack
[Dec  7 13:00:55] VERBOSE[51789][C-00000001] pbx.c: Executing [600@internal:3] Hangup("PJSIP/alice-00000000", "") in new stack
[Dec  7 13:00:57] VERBOSE[51791][C-00000002] pbx.c: Executing [601@internal:1] NoOp("PJSIP/alice-00000001", "internal の 601") in new stack
```

`600` は `[services]` の行が、`601` は `[internal]` の行が実行された。**同じ番号が両方にあると、自分のコンテキストの行が、取り込んだ側の行を隠す。** 共通の `[services]` のなかの番号を、特定の部署だけ別の動きにしたいときは、その部署のコンテキストに、同じ番号を書き直せばよい。

## 使い方

`include` は、コンテキストを、権限の単位として組み合わせるときに使う。たとえば、外線への発信ができる内線と、できない内線を分けるなら、次のように作る。

```ini
; 構成の例（実行していない）
[services]
; 全員が使う案内

[outbound]
; 外線への発信

[internal-basic]
include => services

[internal-full]
include => services
include => outbound
```

`endpoint` の `context=` に、`internal-basic` か `internal-full` を指定する。外線への発信を許す電話機だけが、`internal-full` に入る。コンテキストを分けて、`include` でつなぐ構成は外線の章でも使う（[「外線発信と着信」](../trunks/routing.md)）。
