# `Gosub()`: サブルーチンを使う

同じ処理を、いくつもの番号のダイヤルプランに書き写している。たとえば「通話の記録をログに残してから、内線を呼ぶ」という数行である。書き写した行は直すときに、全部を直さなければならない。サブルーチンはそのような繰り返しを一箇所にまとめる。

## 書き方

サブルーチンはふつうのエクステンとして書く。慣例として、サブルーチン専用のコンテキストに、エクステン名を `s` にして置く。呼び出す側は `Gosub(コンテキスト,エクステン,プライオリティ(引数,...))` を使う。サブルーチンの中では引数を `${ARG1}`、`${ARG2}`、…、引数の数を `${ARGC}` で読む。`Return()` で、呼び出した場所の次の行へ戻る。

```ini
; /etc/asterisk/extensions.conf
[sub-greet]
exten => s,1,NoOp(サブルーチン: arg1=${ARG1} arg2=${ARG2} argc=${ARGC})
 same => n,Return(done-${ARG1})

[internal]
exten => 830,1,Gosub(sub-greet,s,1(Alice,Bob))
 same => n,NoOp(戻り値は ${GOSUB_RETVAL})
 same => n,Hangup()
```

`Return()` に値を渡すと、呼び出した側で `${GOSUB_RETVAL}` として読める。

```console
$ bash -c "grep -E 'Executing' /var/log/asterisk/full | sed 's/.*Executing //' | grep -E 'Gosub|sub-greet|830@internal:2' | sed 's/(\"[^\"]*\", /(/; s/ in new stack//'"
[830@internal:1] Gosub("sub-greet,s,1(Alice,Bob)")
[s@sub-greet:1] NoOp("サブルーチン: arg1=Alice arg2=Bob argc=2")
[s@sub-greet:2] Return("done-Alice")
[830@internal:2] NoOp("戻り値は done-Alice")
```

`830` の `Gosub()` が `sub-greet` の `s` の 1 行目へ移り、`ARG1` が `Alice`、`ARG2` が `Bob`、`ARGC` が 2 になった。`Return(done-Alice)` で、呼び出した場所の次の行（`830@internal:2`）へ戻り、`GOSUB_RETVAL` が `done-Alice` になっている。

## 条件つきの呼び出し

`GosubIf(式?真のときの呼び出し:偽のときの呼び出し)` は、式で、呼び出すサブルーチンを選ぶ。`GosubIf($[${DIALSTATUS}=NOANSWER]?sub-vm,s,1(200))` のように、`Dial()` の結果に応じた処理を、サブルーチンに任せられる。

## `Dial()` の前後でサブルーチンを動かす

`Dial()` のオプション `U(サブルーチン^引数)` は、相手が応答した直後に、相手側のチャンネルで、サブルーチンを実行する。`B(...)` は、かけた側の呼び出しの前に、`b(...)` は、相手側を呼び出す前に実行する。通話の開始を記録する、通話の録音を始める、といった処理を、サブルーチンに書いておくと、`Dial()` を使うすべての行から、同じ処理を呼べる。`Dial()` のオプションの全体は `core show application Dial` に書かれている。

## `Macro()` の廃止

古い設定には、`Macro()` でサブルーチンを書いたものがある。`Macro()` は、Asterisk 21 で削除された（[「旧版からの移行」](../appendix/migration.md)）。24 では使えないので、`Gosub()` に書き換える。`Macro(名前,引数)` は、`[macro-名前]` コンテキストの `s` を呼ぶ形だった。`Gosub(sub-名前,s,1(引数))` と `Return()` に置き換える。引数の読み方も `${ARG1}` と同じである。
