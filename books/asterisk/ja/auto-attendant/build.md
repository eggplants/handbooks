# 自動応答を組み立てる

代表番号にかかってきた電話を、営業は bob、サポートは carol、それ以外は受付（alice）へ、ボタンで振り分ける自動応答を作る。

## 案内の音声を録音する

自動応答の案内は自分の言葉で録音する。電話機から、`Record()` で録音できる。録音の先は独自の音声を置く `/var/lib/asterisk/sounds/custom` にする。

```console
$ bash -c "mkdir -p /var/lib/asterisk/sounds/custom && chown asterisk:asterisk /var/lib/asterisk/sounds/custom && ls -ld /var/lib/asterisk/sounds/custom"
drwxr-xr-x 2 asterisk asterisk 4096 Dec  7 13:53 /var/lib/asterisk/sounds/custom
```

```ini
; /etc/asterisk/extensions.conf
[internal]
exten => 510,1,Answer()
 same => n,Record(/var/lib/asterisk/sounds/custom/greeting.ulaw,2,4,k)
 same => n,Playback(custom/greeting)
 same => n,Hangup()
```

`Record(ファイル名.形式,無音の許容秒数,最大の秒数,オプション)` は、ビープ音のあと、電話機から来る音声を録音する。オプション `k` は電話を切っても、録音を残す。この環境の電話機は、実際の声のかわりに、試験用の音（一定の高さの音）を送るので、録音の中身は、音声ではなく、音である。実際の自動応答では、担当者が自分の声で案内を読む。

```console
$ ls -l /var/lib/asterisk/sounds/custom
total 32
-rw-r--r-- 1 asterisk asterisk 32000 Dec  7 13:53 greeting.ulaw
```

4 秒の録音が 32000 バイト（`ulaw` は 1 秒 8000 バイト）の `greeting.ulaw` になった。

## メニューを書く

```ini
; /etc/asterisk/extensions.conf
[aa]
exten => s,1,Answer()
 same => n,Set(TRIES=0)
 same => n(menu),Set(TRIES=$[${TRIES}+1])
 same => n,GotoIf($[${TRIES}>3]?bye)
 same => n,Background(custom/greeting)
 same => n,WaitExten(2)
 same => n,Goto(menu)
 same => n(bye),Playback(vm-goodbye)
 same => n,Hangup()

exten => 1,1,NoOp(営業へ)
 same => n,Dial(PJSIP/bob,20)
 same => n,Hangup()
exten => 2,1,NoOp(サポートへ)
 same => n,Dial(PJSIP/carol,20)
 same => n,Hangup()
exten => 0,1,NoOp(受付へ)
 same => n,Dial(PJSIP/alice,20)
 same => n,Hangup()

exten => i,1,Playback(pbx-invalid)
 same => n,Goto(s,menu)

[internal]
exten => 520,1,Goto(aa,s,1)
```

- `s`: 自動応答に入ったときの最初の行き先である。`s` は、番号を伴わないエクステン（ダイヤルされた番号がない）に使う名前である。
- `TRIES`: メニューを聞いた回数。3 回を超えたら、案内して切る。何も押さない、または間違えるたびに、案内を繰り返すと、永久に続いてしまう。
- `Background(custom/greeting)` のあと `WaitExten(2)` で、案内のあと 2 秒、ボタンを待つ。何も押されなければ、続く `Goto(menu)` で、メニューの最初に戻る。**`WaitExten()` の次に行が続いていれば、時間切れのあとは `t` ではなく、その次の行へ進む。** `t` が使われるのは、`WaitExten()` が、そのエクステンの最後の行のときである（[「`Background()` と `WaitExten()`: ボタンで分岐する」](../dialplan/interactive.md)）。
- `1`、`2`、`0`: メニューの選択肢。それぞれ、bob、carol、alice を呼び出す。
- `i`: 無効なボタンのとき。案内を流して、メニューへ戻る。

## 試す

`520` で、自動応答に入る（実際には、外線の着信を、ここへ向ける）。メニューで、`1` を押す。

```console
$ bash -c "grep -E 'Executing' /var/log/asterisk/full | sed 's/.*Executing //; s/(\"PJSIP[^\"]*\", /(/; s/ in new stack//'"
[520@internal:1] Goto("aa,s,1")
[s@aa:1] Answer("")
[s@aa:2] Set("TRIES=0")
[s@aa:3] Set("TRIES=1")
[s@aa:4] GotoIf("0?bye")
[s@aa:5] BackGround("custom/greeting")
[1@aa:1] NoOp("営業へ")
[1@aa:2] Dial("PJSIP/bob,20")
$ asterisk -rx 'core show channels' | grep -E 'PJSIP'
PJSIP/alice-00000001                                             1@aa:2                           Up      Dial(PJSIP/bob,20)
PJSIP/bob-00000002                                               1@internal:1                     Ringing AppDial((Outgoing Line))
```

`Background()` の途中で `1` を押すと、`1@aa` が動き、bob の電話が鳴った。

何も押さずに待つと、案内が繰り返され、3 回で切れる。

```console
$ bash -c "grep -E 'Executing' /var/log/asterisk/full | sed 's/.*Executing //; s/(\"PJSIP[^\"]*\", /(/; s/ in new stack//' | grep -E 'Set|Playback|WaitExten|Hangup|Goto'"
[520@internal:1] Goto("aa,s,1")
[s@aa:2] Set("TRIES=0")
[s@aa:3] Set("TRIES=1")
[s@aa:4] GotoIf("0?bye")
[s@aa:6] WaitExten("2")
[s@aa:7] Goto("menu")
[s@aa:3] Set("TRIES=2")
[s@aa:4] GotoIf("0?bye")
[s@aa:6] WaitExten("2")
[s@aa:7] Goto("menu")
[s@aa:3] Set("TRIES=3")
[s@aa:4] GotoIf("0?bye")
[s@aa:6] WaitExten("2")
[s@aa:7] Goto("menu")
[s@aa:3] Set("TRIES=4")
[s@aa:4] GotoIf("1?bye")
[s@aa:8] Playback("vm-goodbye")
[s@aa:9] Hangup("")
```

`WaitExten()` が時間切れになるたびに `Goto(menu)` でメニューに戻り、`TRIES` が増える。`TRIES` が 4 になったところで、`GotoIf()` が `bye` へ移り、`vm-goodbye` を流して切った。

## 時間帯で切り替える

営業時間外は案内を変える。`s` の先頭で、`GotoIfTime()` により、営業時間外の枝へ分ける。

```ini
; 構成の例（実行していない）
exten => s,1,Answer()
 same => n,GotoIfTime(09:00-18:00,mon-fri,*,*?open:closed)
 same => n(closed),Playback(custom/closed)
 same => n,VoiceMail(100@default,u)
 same => n,Hangup()
 same => n(open),Set(TRIES=0)
 same => n(menu),...
```

営業時間外の案内（`custom/closed`）を録音しておき、そのあと、ボイスメールに回す（[「`VoiceMail()` と `VoiceMailMain()`: 留守番電話を使う」](../voicemail/dialplan.md)）。時間帯の判定は、Asterisk が動くコンピューターの時刻で行う（[「`GotoIf()` と `GotoIfTime()`: 条件で分岐する」](../dialplan-advanced/branching.md)）。

## 外線の着信を向ける

外線の事業者からの着信を、自動応答へつなぐには、外線のコンテキストの、代表番号のエクステンから、`Goto(aa,s,1)` へ向ける（[「外線発信と着信」](../trunks/routing.md)）。

```ini
; 構成の例（実行していない）
[from-itsp]
exten => 5550100,1,Goto(aa,s,1)
```

## 設計で気をつけること

- メニューは浅く、短くする。三つか四つの選択肢にとどめ、最初に、いちばん多い選択肢を、案内する。
- メニューの外へ出る道を残す。`0` で受付へつなぐなど、メニューにない用事の人を、人につなぐ道を作る。
- ボタンを待つあいだに、案内を再生し続けない。かけた人が答えを押しやすいように、案内のあと、短い時間（上の例は 2 秒）待つ。
- 内線番号のダイヤルを許すときは、メニューのボタンと、内線番号の頭の数字が重ならないようにする。`1` が営業なのに、内線 `100` を許すと、`1` を押したあと、続きの桁を待つため、`WaitExten()` が、すぐに `1` へ進まない。
