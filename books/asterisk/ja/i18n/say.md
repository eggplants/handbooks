# 日時と数字の読み上げ

「ただいまの時刻は 10 時 20 分です」のように、数字や日時を読み上げさせたい。`SayNumber()`、`SayDigits()`、`SayUnixTime()` のような、読み上げの関数が用意されている。ただし、言語によって、対応の程度が違う。

## 読み上げの関数

| アプリケーション | 内容 |
|---|---|
| `SayNumber(1234)` | 数として読む（千二百三十四） |
| `SayDigits(567)` | 一桁ずつ読む（五、六、七） |
| `SayAlpha(AB)` | アルファベットを一文字ずつ読む |
| `SayUnixTime(時刻,タイムゾーン,書式)` | UNIX 時間（秒）を、日時として読む |

次のダイヤルプランで、英語（`en`）と日本語（`ja`）の違いを確かめる。時刻は UNIX 時間 `1796606400`（日本時間の 2026 年 12 月 7 日 10 時 20 分）である。

```ini
; /etc/asterisk/extensions.conf
[internal]
exten => 810,1,Answer()
 same => n,Set(CHANNEL(language)=en)
 same => n,SayUnixTime(1796606400,Asia/Tokyo,ABdY 'digits/at' IMp)
 same => n,Hangup()

exten => 811,1,Answer()
 same => n,Set(CHANNEL(language)=ja)
 same => n,SayNumber(1234)
 same => n,Hangup()

exten => 812,1,Answer()
 same => n,Set(CHANNEL(language)=ja)
 same => n,SayDigits(567)
 same => n,Hangup()

exten => 813,1,Answer()
 same => n,Set(CHANNEL(language)=ja)
 same => n,SayUnixTime(1796606400,Asia/Tokyo,YmdHM)
 same => n,Hangup()
```

## 英語: `SayUnixTime()`

書式の文字は、`A` が曜日、`B` が月、`d` が日、`Y` が年、`I` が 12 時間制の時、`M` が分、`p` が午前・午後を表す。`'digits/at'` のように引用符で囲んだものは、音声ファイルの名前として、そのまま再生される。

```console
$ bash -c "grep Playing /var/log/asterisk/full | sed 's/.*Playing //; s/ (language .en.)//' | tr '\n' ' '"
'digits/day-1.ulaw' 'digits/mon-11.ulaw' 'digits/h-7.ulaw' 'digits/2.ulaw' 'digits/thousand.ulaw' 'digits/20.ulaw' 'digits/6.ulaw' 'digits/at.ulaw' 'digits/10.ulaw' 'digits/20.ulaw' 'digits/a-m.ulaw'
```

曜日（`day-1` は月曜日）、月（`mon-11` は 12 月）、日（`h-7` は七日）、年（`2`、`thousand`、`20`、`6`）、`at`、時（`10`）、分（`20`）、午前（`a-m`）の順に、ファイルが続けて再生された。英語の読み上げはこのとおり、日時を部品の音声に分けて組み立てる。

`SayUnixTime()` の第二引数のタイムゾーンを省くと、Asterisk を動かしているコンピューターのタイムゾーンで読み上げる。Asterisk は `TZ` 環境変数ではなく、`/etc/localtime` を読む（[「ディレクトリとファイル」](../architecture/files.md)と合わせて、この環境のコンテナも `/etc/localtime` を日本時間にしている）。

## 日本語: 数字を一桁ずつ

`SayDigits(567)` は、一桁ずつ読むので、言語に左右されない。

```console
$ bash -c "grep Playing /var/log/asterisk/full | sed 's/.*Playing //' | tr '\n' ' '"
'digits/5.ulaw' (language 'ja') 'digits/6.ulaw' (language 'ja') 'digits/7.ulaw' (language 'ja')
```

日本語の `digits/5`、`digits/6`、`digits/7` が再生された。電話番号や、暗証番号を読み上げるなら、`SayDigits()` が確実である。

## 日本語: `SayNumber()` の落とし穴

数として読む `SayNumber(1234)` を、日本語で実行する。

```console
$ bash -c "grep -E 'WARNING|Playing' /var/log/asterisk/full | sed 's/.*say.c: //; s/.*Playing //' | cut -c1-110"
Language ja not currently supported, defaulting to English
'digits/1.ulaw' (language 'ja')
'digits/thousand.ulaw' (language 'ja')
'digits/2.ulaw' (language 'ja')
'digits/hundred.ulaw' (language 'ja')
'digits/30.ulaw' (language 'ja')
'digits/4.ulaw' (language 'ja')
```

**`ja` は、`SayNumber()` の対応する言語に入っていない。** Asterisk は警告（`Language ja not currently supported`）を出して、英語の語順で数を読む。上の出力のとおり、「1 千 2 百 30 4」のように、日本語の音声ファイル（`digits/1`、`digits/thousand` など）を、英語の規則でつなぐので、日本語として自然な読み上げにならない。

`SayUnixTime()` も、`ja` では途中で破綻する。

```console
$ bash -c "grep -E 'WARNING' /var/log/asterisk/full | sed 's/.*WARNING.[0-9]*.[^ ]* //' | cut -c1-110"
file.c: File digits/26 does not exist in any format
file.c: Unable to open digits/26 (format (ulaw))
say.c: Unable to play message digits/26
say.c: Unknown character in datetime format YmdHM: m at pos 1
```

年の読み上げに必要な音声ファイル（`digits/26`）がなく、書式の文字の一部も認識されないという警告が並ぶ。日付と時刻を、日本語で読み上げることは、このままではできない。

日本語で、金額や時刻を自然に読み上げさせたい場合の選択肢は、三つある。

- 読み上げる言葉の数が少ないなら、`Playback(digits/1&digits/hundred)` のように、音声ファイルを一つずつ並べて、ダイヤルプランに書く。
- `say.conf` の `mode=new` を使い、数や日時の読み上げの規則を、設定ファイルに書く。規則の書き方は、サンプルの `say.conf.sample` に説明がある。
- 外部の音声合成（TTS）を使って、読み上げる文を、音声ファイルにして再生する。

これらは動かして確かめていない。
