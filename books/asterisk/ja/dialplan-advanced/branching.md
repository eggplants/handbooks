# `GotoIf()` と `GotoIfTime()`: 条件で分岐する

昼間は担当者の電話を鳴らし、夜は留守番電話に回したい。bob が出なければ carol を鳴らし、bob が出て通話が終わったら、carol は鳴らさない。条件によってダイヤルプランの行き先を変える。

## `GotoIf()`: 式で分岐する

`GotoIf(式?真のとき:偽のとき)` は、式が真なら前の行き先へ、偽なら後ろの行き先へ移る。行き先は `Goto()` と同じ書き方（`[[コンテキスト,]エクステン,]プライオリティ`）で、ラベルでもよい。片方を省くと、その場合は移らずに、次の行へ進む。

```ini
; /etc/asterisk/extensions.conf
[internal]
exten => 821,1,Set(x=${EXTEN})
 same => n,GotoIf($["${x}" = "821"]?yes:no)
 same => n(yes),NoOp(yes の枝)
 same => n,Goto(end)
 same => n(no),NoOp(no の枝)
 same => n(end),NoOp(end)
 same => n,Hangup()

exten => 824,1,Set(empty=)
 same => n,NoOp(a=${IF($[${empty} = "a"]?y:n)})
 same => n,NoOp(b=${IF($["${empty}" = "a"]?y:n)})
 same => n,Hangup()
```

```console
$ bash -c "grep NoOp /var/log/asterisk/full | sed 's/.*NoOp(\"[^\"]*\", \"//; s/\") in new stack//'"
yes の枝
end
```

`yes` の枝を実行し、`Goto(end)` で `no` の枝を飛ばして、`end` へ進んだ。

式の中で変数の値を文字列として比べるときは、`"${x}"` のように、引用符で囲む。値が空のとき、囲んだ場合と囲まない場合で、どうなるかを確かめる。

```console
$ bash -c "grep -E 'NoOp|WARNING' /var/log/asterisk/full | sed 's/.*NoOp(\"[^\"]*\", \"//; s/\") in new stack//; s/.*WARNING.[0-9]*.[^ ]* //' | cut -c1-110"
ast_expr2.fl: ast_yyerror():  syntax error: syntax error, unexpected '=', expecting $end; Input:
ast_expr2.fl: If you have questions, please refer to https://docs.asterisk.org/Configuration/Dialplan/Variable
a=
b=n
```

囲まなかった `a` の行は `syntax error: unexpected '='` の警告を出して、結果が空になった。値が空だと、`$[ = "a"]` という、左辺のない式になるためである。囲んだ `b` の行は `$["" = "a"]` として評価され、偽（`n`）になった。**変数の値を式で比べるときは、必ず引用符で囲む。**

## 呼び出しの結果で分岐する

[「`Dial()`: 内線に電話をかける」](../dialplan/dial.md)で、`Dial()` を続けて書くと、通話が終わったあとも次の行へ進むことを見た。`${DIALSTATUS}` を調べて、通話が成立していたら、そこで終わらせる。

```ini
; /etc/asterisk/extensions.conf
[internal]
exten => 500,1,Dial(PJSIP/bob,4)
 same => n,GotoIf($["${DIALSTATUS}" = "ANSWER"]?done)
 same => n,Dial(PJSIP/carol,15)
 same => n(done),Hangup()
```

bob が出て、通話が終わった場合は、carol を鳴らさない。bob が応答したあと、bob の側から切る。

```console
$ grep -E 'Executing|answered' /var/log/asterisk/full
[Dec  7 13:18:31] VERBOSE[55772][C-00000003] pbx.c: Executing [500@internal:1] Dial("PJSIP/alice-00000000", "PJSIP/bob,4") in new stack
[Dec  7 13:18:33] VERBOSE[55772][C-00000003] app_dial.c: PJSIP/bob-00000001 answered PJSIP/alice-00000000
```

`Dial(PJSIP/bob,4)` が応答して終わったあと、`GotoIf()` が `done` へ移り、`Dial(PJSIP/carol,15)` は実行されなかった。

## `GotoIfTime()`: 時間帯で分岐する

`GotoIfTime(時間,曜日,日,月?真のとき:偽のとき)` は、いまの時刻が指定した範囲にあるかで分岐する。時間は `9:00-18:00`、曜日は `mon-fri`、日と月は `*`（すべて）のように書く。時刻は Asterisk を動かしているコンピューターの時刻（`/etc/localtime`）で判断する。

営業時間内の動きと、時間外の動きを、一日の全部と、ほんの一分間の枠で試す。

```ini
; /etc/asterisk/extensions.conf
[internal]
exten => 822,1,GotoIfTime(00:00-23:59,*,*,*?open:closed)
 same => n(open),NoOp(いまは営業時間内)
 same => n,Hangup()
 same => n(closed),NoOp(いまは営業時間外)
 same => n,Hangup()

exten => 823,1,GotoIfTime(00:00-00:01,*,*,*?open:closed)
 same => n(open),NoOp(いまは営業時間内)
 same => n,Hangup()
 same => n(closed),NoOp(いまは営業時間外)
 same => n,Hangup()
```

```console
$ bash -c "grep NoOp /var/log/asterisk/full | sed 's/.*NoOp(\"[^\"]*\", \"//; s/\") in new stack//'"
いまは営業時間内
いまは営業時間外
```

一日の全部を指定した `822` は営業時間内に、午前零時からの一分間だけの `823` は営業時間外になった。営業時間の判定を、コンテキストの切り替えで行う方法もある。`include => コンテキスト,時間,曜日,日,月` と書くと、その時間帯だけ、コンテキストを取り込める。時間帯の指定は `GotoIfTime()` と同じ書式である。

**時刻は Asterisk が動くコンピューターのタイムゾーンで判断される。** 事務所と別のタイムゾーンのサーバーで動かすと、営業時間がずれる。この環境のように、`/etc/localtime` を、事務所のタイムゾーンに合わせておく（[「ディレクトリとファイル」](../architecture/files.md)）。`GotoIfTime()` は、第五引数にタイムゾーンを書けて、書けば、サーバーの設定に左右されない。
