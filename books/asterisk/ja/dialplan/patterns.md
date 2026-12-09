# パターンマッチング

内線が百台あるときに、`exten => 100,...` から `exten => 199,...` までの百行を書くのは現実的ではない。外線の番号のように、頭の数字だけ決まっていて、あとは何でも通す、という書き方もしたい。番号の型（パターン）を書けば、一行で数多くの番号に対応できる。

## パターンの書き方

番号が `_` で始まると、その行はパターンとして扱われる。

| 記号 | 意味 |
|---|---|
| `X` | 0 から 9 の数字一つ |
| `Z` | 1 から 9 の数字一つ |
| `N` | 2 から 9 の数字一つ |
| `[1-5]`、`[135]` | 括弧の中の数字（範囲、または列挙）の一つ |
| `.` | 一つ以上の任意の文字 |
| `!` | ゼロ個以上の任意の文字 |

`_1XX` は、100 から 199 の三桁の番号に、`_9X.` は、9 と数字一つで始まり、そのあとに一文字以上が続く番号に、当てはまる。

```ini
; /etc/asterisk/extensions.conf
[internal]
exten => 100,1,NoOp(exact ${EXTEN})
exten => _1XX,1,NoOp(1XX ${EXTEN})
exten => _[2-5]XX,1,NoOp(2-5XX ${EXTEN})
exten => _9X.,1,NoOp(outbound ${EXTEN} -> ${EXTEN:1})
exten => _0Z.,1,NoOp(zero ${EXTEN})
exten => _N.,1,NoOp(N. ${EXTEN})
```

`dialplan show <番号>@<コンテキスト>` は、その番号に当てはまる行を、すべて出す。

```console
$ asterisk -rx 'dialplan show 100@internal'
[ Context 'internal' created by 'pbx_config' ]
  '100' =>          1. NoOp(exact ${EXTEN})                       [extensions.conf:3]
  '_1XX' =>         1. NoOp(1XX ${EXTEN})                         [extensions.conf:4]

-= 2 extensions (2 priorities) in 1 context. =-
$ asterisk -rx 'dialplan show 350@internal'
[ Context 'internal' created by 'pbx_config' ]
  '_[2-5]XX' =>     1. NoOp(2-5XX ${EXTEN})                       [extensions.conf:5]
  '_N.' =>          1. NoOp(N. ${EXTEN})                          [extensions.conf:8]

-= 2 extensions (2 priorities) in 1 context. =-
$ asterisk -rx 'dialplan show 9005551234@internal'
[ Context 'internal' created by 'pbx_config' ]
  '_9X.' =>         1. NoOp(outbound ${EXTEN} -> ${EXTEN:1})      [extensions.conf:6]
  '_N.' =>          1. NoOp(N. ${EXTEN})                          [extensions.conf:8]

-= 2 extensions (2 priorities) in 1 context. =-
```

## 複数の行が当てはまるとき

`100` は、`100`（完全一致）にも `_1XX` にも当てはまる。`350` は、`_[2-5]XX` にも `_N.` にも当てはまる。実際には、より限定された型が優先される。完全一致の `100` が `_1XX` より優先され、`_[2-5]XX` が `_N.` より優先される。`dialplan show` が出す順番は優先して使われる順番である。

実際に電話して確かめる。

```console
$ grep 'NoOp' /var/log/asterisk/full
[Dec  7 13:00:02] VERBOSE[51575][C-00000001] pbx.c: Executing [100@internal:1] NoOp("PJSIP/alice-00000000", "exact 100") in new stack
[Dec  7 13:00:04] VERBOSE[51576][C-00000002] pbx.c: Executing [350@internal:1] NoOp("PJSIP/alice-00000001", "2-5XX 350") in new stack
[Dec  7 13:00:06] VERBOSE[51577][C-00000003] pbx.c: Executing [9005551234@internal:1] NoOp("PJSIP/alice-00000002", "outbound 9005551234 -> 005551234") in new stack
```

`100` では完全一致の行が、`350` では `_[2-5]XX` が、`9005551234` では `_9X.` が実行された。

## `${EXTEN:1}`: 番号の一部を取り出す

外線に出るために、頭に `9` を付けてダイヤルさせる運用がある。`9` は、外線を使う合図で、実際に外線へ渡す番号には要らない。`${EXTEN:1}` は、`${EXTEN}` の 1 文字目を飛ばした残り（先頭から 1 文字を落とした文字列）を取り出す。`9005551234` なら `005551234` になる（上の `->` の右側）。`${EXTEN:2:3}` のように、二つ目の数で、取り出す長さを指定できる。この記法は[「外線発信と着信」](../trunks/routing.md)で使う。

## 型を書くときの注意

**パターンが広すぎると、意図しない番号まで当てはまる。** `_N.` のように、何にでも当てはまる型を、内線から外線へ発信できるコンテキストに置くと、番号を間違えた通話も、外線に出ていく。外線への発信を許す型は桁数と先頭の数字を、できるだけ絞って書く。
