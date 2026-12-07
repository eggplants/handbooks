# 式とダイヤルプラン関数

かけてきた人の番号の桁数で分岐したい。日付を `2026/12/07` の形にして読み上げたい。通話の長さが 40 秒を超えたかを調べたい。値を計算し、文字列を加工するには、式（`$[ ]`）と関数（`${関数()}`）を使う。

## 式: `$[ ]`

`$[ ]` の中は数の計算と、比較、文字列の照合を書ける式として評価される。

| 書き方 | 例 | 結果 |
|---|---|---|
| 四則演算、剰余 | `$[6*7]`、`$[17%5]` | 42、2 |
| 比較 | `$[3>2]` | 1（真）。偽なら 0 |
| 正規表現の照合 | `$["abc123" : "abc"]` | 3（一致した長さ）。一致しなければ 0 |

式は `Set(n=$[6*7])` のように、値を作るところに書く。`GotoIf()` の条件にも使う（[「`GotoIf()` と `GotoIfTime()`: 条件で分岐する」](branching.md)）。

## 関数: `${関数(引数)}`

関数は `${関数名(引数)}` と書くと値に置き換わる。`Set(関数名(引数)=値)` と書くと、その関数が表すものに値を書き込む。たとえば、`${CALLERID(num)}` はかけてきた人の番号を読み、`Set(CALLERID(num)=5550100)` は書き換える。使える関数は `core show functions` で一覧でき、このビルドには 212 個ある。使い方は `core show function <名前>` で見る。

次のダイヤルプランはよく使う関数と式を `NoOp()` で出力する。

```ini
; /etc/asterisk/extensions.conf
[globals]
LIMIT=40

[internal]
exten => 820,1,Answer()
 same => n,Set(n=$[6*7])
 same => n,Set(path=2026-12-07)
 same => n,Set(name=Alice Smith)
 same => n,NoOp(n=${n} len=${LEN(${name})} year=${CUT(path,-,1)} month=${CUT(path,-,2)})
 same => n,NoOp(upper=${TOUPPER(${name})} replace=${STRREPLACE(name,Smith,Jones)} qty=${FIELDQTY(path,-)})
 same => n,NoOp(math=${MATH(7*6,int)} mod=$[17%5] cmp=$[3>2] if=${IF($[${n}>${LIMIT}]?large:small)})
 same => n,NoOp(date=${STRFTIME(1796606400,Asia/Tokyo,%Y/%m/%d %H:%M)})
 same => n,NoOp(regex=${REGEX("^[0-9]+$" ${EXTEN})} sub=${name:0:5} tail=${name:-5})
 same => n,NoOp(match=$["abc123" : "abc"] nomatch=$["xyz" : "abc"])
 same => n,Hangup()
```

```console
$ bash -c "grep NoOp /var/log/asterisk/full | sed 's/.*NoOp(\"[^\"]*\", \"//; s/\") in new stack//'"
n=42 len=11 year=2026 month=12
upper=ALICE SMITH replace=Alice Jones qty=3
math=42 mod=2 cmp=1 if=large
date=2026/12/07 10:20
regex=1 sub=Alice tail=Smith
match=3 nomatch=0
```

| 関数、書き方 | 内容 |
|---|---|
| `${LEN(${name})}` | 文字列の長さ（11） |
| `${TOUPPER(${name})}` | 大文字にする |
| `${CUT(path,-,1)}` | `path` の値を `-` で区切った、1 番目（2026） |
| `${STRREPLACE(name,Smith,Jones)}` | `name` の値の `Smith` を `Jones` に置き換える |
| `${FIELDQTY(path,-)}` | `path` の値が、`-` で区切ると、いくつに分かれるか（3） |
| `${MATH(7*6,int)}` | 計算して、整数で返す |
| `${IF(式?真の値:偽の値)}` | 条件で値を選ぶ |
| `${STRFTIME(秒,タイムゾーン,書式)}` | UNIX 時間を日時の文字列にする |
| `${REGEX("パターン" 文字列)}` | パターンに一致すれば 1 |
| `${name:0:5}`、`${name:-5}` | 部分文字列（先頭から 5 文字、末尾から 5 文字） |

**関数によって、引数が値であるものと、変数の名前であるものがある。** `LEN` と `TOUPPER` は値を取るので、変数の値を使うには `${LEN(${name})}` と書く。`${LEN(name)}` と書くと、`name` という四文字の文字列の長さ（4）になる。`CUT`、`STRREPLACE`、`FIELDQTY` は、変数の名前を取るので、`${CUT(path,-,1)}` のように、`${}` を付けずに書く。どちらの取り方かは `core show function <名前>` の説明の引数で確かめる。

`MATH()` の結果は型を指定しないと、小数になる（`42.000000`）。整数がほしいときは、第二引数に `int` を指定するか、式 `$[ ]` を使う。

## 値の取り出しを CLI で試す

ダイヤルプランを書き換えなくても、`dialplan eval function` で、関数を一つだけ評価できる。

```console
$ asterisk -rx 'dialplan eval function LEN(abcde)'
Return Value: Success (0)
Result: 5
$ asterisk -rx 'dialplan eval function STRFTIME(1796606400,Asia/Tokyo,%Y-%m-%d)'
Return Value: Success (0)
Result: 2026-12-07
```

チャンネルの値が要らない関数だけが使える。`${CUT(path,-,1)}` のように変数を読む関数は、変数のある通話の中でしか試せない。

## 関数を悪用されないために

`SHELL()` のように、外のコマンドを実行する関数や、`System()` のようなアプリケーションに、電話をかけた人が決められる値（かけてきた番号の表示名、入力した桁）をそのまま渡すと、意図しないコマンドが実行される。電話の入力は必ず検証してから使う（[「ダイヤルプランの落とし穴」](../security/dialplan.md)）。
