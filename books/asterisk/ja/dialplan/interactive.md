# `Background()` と `WaitExten()`: ボタンで分岐する

「営業は 1、サポートは 2 を押してください」と案内する電話に、電話をかけた人がボタンで行き先を選べるようにする。ダイヤルプランでは、案内の音声を流しながら押されたボタンを受け付け、そのボタンの番号のエクステンへ移ることで作る。

## ボタンの入力を受け付ける

```ini
; /etc/asterisk/extensions.conf
[internal]
exten => 610,1,Answer()
 same => n,Background(demo-thanks)
 same => n,WaitExten(5)

exten => 1,1,Verbose(1,1 が押された)
 same => n,Hangup()

exten => 2,1,Verbose(1,2 が押された)
 same => n,Hangup()

exten => i,1,Verbose(1,無効な入力)
 same => n,Hangup()

exten => t,1,Verbose(1,時間切れ)
 same => n,Hangup()
```

- `Background(demo-thanks)`: 音声を流す。流している最中に押されたボタンは、その場で受け付けて、音声を止める。
- `WaitExten(5)`: 音声が終わったあと、さらに 5 秒、ボタンを待つ。
- `1`、`2`: 押されたボタンと同じ番号のエクステンへ、同じコンテキストの中で移る。
- `i`（invalid）: 押された番号に当たるエクステンがないときの行き先である。
- `t`（timeout）: 待ったが、何も押されなかったときの行き先である。

alice が `610` に発信し、音声を聞いているあいだに `1` を押す。

```console
$ grep -E 'Executing|app_verbose' /var/log/asterisk/full
[Dec  7 12:55:50] VERBOSE[50567][C-00000001] pbx.c: Executing [610@internal:1] Answer("PJSIP/alice-00000000", "") in new stack
[Dec  7 12:55:50] VERBOSE[50567][C-00000001] pbx.c: Executing [610@internal:2] BackGround("PJSIP/alice-00000000", "demo-thanks") in new stack
[Dec  7 12:55:53] VERBOSE[50567][C-00000001] pbx.c: Executing [1@internal:1] Verbose("PJSIP/alice-00000000", "1,1 が押された") in new stack
[Dec  7 12:55:53] VERBOSE[50567][C-00000001] app_verbose.c: 1 が押された
[Dec  7 12:55:53] VERBOSE[50567][C-00000001] pbx.c: Executing [1@internal:2] Hangup("PJSIP/alice-00000000", "") in new stack
```

`Background()` の途中で `1` が押されると、ダイヤルプランは `[1@internal:1]` に移った。`Background()` は、そこで音声を止めている。

## 無効な入力と時間切れ

`9` のように、エクステンのない番号を押すと、`i` に移る。

```console
$ grep -E 'Executing|app_verbose' /var/log/asterisk/full
[Dec  7 12:55:55] VERBOSE[50581][C-00000002] pbx.c: Executing [610@internal:1] Answer("PJSIP/alice-00000001", "") in new stack
[Dec  7 12:55:55] VERBOSE[50581][C-00000002] pbx.c: Executing [610@internal:2] BackGround("PJSIP/alice-00000001", "demo-thanks") in new stack
[Dec  7 12:55:57] VERBOSE[50581][C-00000002] pbx.c: Executing [i@internal:1] Verbose("PJSIP/alice-00000001", "1,無効な入力") in new stack
[Dec  7 12:55:57] VERBOSE[50581][C-00000002] app_verbose.c: 無効な入力
[Dec  7 12:55:57] VERBOSE[50581][C-00000002] pbx.c: Executing [i@internal:2] Hangup("PJSIP/alice-00000001", "") in new stack
```

何も押さずに待つと、音声の長さと `WaitExten(5)` の 5 秒の合計を過ぎたところで、`t` に移る。ここで `WaitExten(5)` は `610` の最後の行である。

```console
$ grep -E 'Executing|app_verbose' /var/log/asterisk/full
[Dec  7 12:55:59] VERBOSE[50594][C-00000003] pbx.c: Executing [610@internal:1] Answer("PJSIP/alice-00000002", "") in new stack
[Dec  7 12:55:59] VERBOSE[50594][C-00000003] pbx.c: Executing [610@internal:2] BackGround("PJSIP/alice-00000002", "demo-thanks") in new stack
[Dec  7 12:56:05] VERBOSE[50594][C-00000003] pbx.c: Executing [610@internal:3] WaitExten("PJSIP/alice-00000002", "5") in new stack
[Dec  7 12:56:10] VERBOSE[50594][C-00000003] pbx.c: Executing [t@internal:1] Verbose("PJSIP/alice-00000002", "1,時間切れ") in new stack
[Dec  7 12:56:10] VERBOSE[50594][C-00000003] app_verbose.c: 時間切れ
[Dec  7 12:56:10] VERBOSE[50594][C-00000003] pbx.c: Executing [t@internal:2] Hangup("PJSIP/alice-00000002", "") in new stack
```

**`WaitExten()` の次に行が続いていると、時間切れのあとは、`t` ではなく、その次の行へ進む。** `t` が使われるのは、`WaitExten()` が、そのエクステンの最後の行のときである。次の行へ進んだ先で、メニューへ戻す処理を書く方法は、[「自動応答を組み立てる」](../auto-attendant/build.md)で使う。

**`i` と `t` を書かないと、入力を間違えたり、何も押さなかったりした電話は、案内の途中で黙って切れる。** 何も言わずに切られると、かけた人には理由が分からない。`i` と `t` には案内の音声を再生して、最初の案内に戻す処理を書くのが普通である。

## `Goto()`: 最初に戻る

`Goto(コンテキスト,エクステン,プライオリティ)` は、ダイヤルプランの別の場所へ移る。引数は後ろから省略でき、`Goto(610,1)` はコンテキストを変えず、`Goto(1)` は同じエクステンの中のプライオリティ 1 へ移る。`i` と `t` から最初の案内に戻すと、次のようになる。

```ini
; /etc/asterisk/extensions.conf
[internal]
exten => 610,1,Answer()
 same => n(menu),Background(demo-thanks)
 same => n,WaitExten(5)

exten => 1,1,Verbose(1,1 が押された)
 same => n,Hangup()

exten => 2,1,Verbose(1,2 が押された)
 same => n,Hangup()

exten => i,1,Playback(pbx-invalid)
 same => n,Goto(610,menu)

exten => t,1,Goto(610,menu)
```

`same => n(menu),...` は、次の行に `menu` という名前を付けている。`Goto(610,menu)` は、エクステン `610` の `menu` というラベルの行へ移る。ラベルを使うと、行の数字が変わっても、行き先を書き直さずに済む。

```console
$ grep -E 'Executing' /var/log/asterisk/full | grep -E 'BackGround|Playback|Goto|WaitExten'
[Dec  7 12:56:13] VERBOSE[50624][C-00000004] pbx.c: Executing [610@internal:2] BackGround("PJSIP/alice-00000003", "demo-thanks") in new stack
[Dec  7 12:56:16] VERBOSE[50624][C-00000004] pbx.c: Executing [i@internal:1] Playback("PJSIP/alice-00000003", "pbx-invalid") in new stack
[Dec  7 12:56:20] VERBOSE[50624][C-00000004] pbx.c: Executing [i@internal:2] Goto("PJSIP/alice-00000003", "610,menu") in new stack
[Dec  7 12:56:20] VERBOSE[50624][C-00000004] pbx.c: Executing [610@internal:2] BackGround("PJSIP/alice-00000003", "demo-thanks") in new stack
```

`9` を押すと、`pbx-invalid`（無効な入力を知らせる音声）を再生して、`menu` に戻り、案内がもう一度流れた。
