# `Directory()`: 名前から内線を探す

取引先の人が、内線番号を知らずに、「Bob さんにつないでください」と言う。人の名前から内線を探す案内を、電話機のボタンだけで使えるようにしたい。`Directory()` は、`voicemail.conf` に書いた名前から、電話機のボタンで内線を探す。

## 名前の入力で内線を探す

`Directory(ボイスメールのコンテキスト,ダイヤルプランのコンテキスト,オプション)` の形で使う。名前の候補は第一引数のボイスメールのコンテキスト（`default`）の、メールボックスの名前（`voicemail.conf` の名前の欄）から取る。見つかった人の内線へは第二引数のダイヤルプランのコンテキストで、メールボックスの番号を宛先に、つなぐ。

```ini

exten => 411,1,Directory(default,internal,f)
 same => n,Hangup()
```

オプションの `f` は名前の欄の前のほう（名、first name）で探す。付けなければ、姓（last name）で探す。`voicemail.conf` の名前の欄に一語しか書いていないとき、その名前は姓として扱われず、`f` を付けないと探せない。確かめたところ、一語の名前（`Bob`）は既定の姓の検索では見つからなかった。名と姓を空白で区切って（`Bob Smith`）書けば、既定のままで姓の検索ができる。

alice が `411` に電話して、`Bob` の最初の三文字を、電話機のボタンで入力する。B は 2、O は 6、B は 2 のボタンなので、`262` を押す。

```console
$ grep -E 'Executing|Playing' /var/log/asterisk/full | sed -n '1,2p;/letters/p;/dir-instr/p'
[Dec  7 13:13:11] VERBOSE[54510][C-00000001] pbx.c: Executing [411@internal:1] Directory("PJSIP/alice-00000000", "default,internal,f") in new stack
[Dec  7 13:13:11] VERBOSE[54510][C-00000001] file.c: <PJSIP/alice-00000000> Playing 'dir-welcome.ulaw' (language 'en')
[Dec  7 13:13:17] VERBOSE[54510][C-00000001] file.c: <PJSIP/alice-00000000> Playing 'letters/b.ulaw' (language 'en')
[Dec  7 13:13:17] VERBOSE[54510][C-00000001] file.c: <PJSIP/alice-00000000> Playing 'letters/o.ulaw' (language 'en')
[Dec  7 13:13:18] VERBOSE[54510][C-00000001] file.c: <PJSIP/alice-00000000> Playing 'letters/b.ulaw' (language 'en')
[Dec  7 13:13:19] VERBOSE[54510][C-00000001] file.c: <PJSIP/alice-00000000> Playing 'dir-instr.ulaw' (language 'en')
```

`Directory()` が、入力した三文字（`b`、`o`、`b`）を読み上げて、候補を確認する（`dir-instr`）。`1` を押して確定すると、`Directory()` が `[200@internal]` へ進み、bob の内線を呼び出す。

```console
$ grep -E 'Executing|ringing' /var/log/asterisk/full | tail -n 2
[Dec  7 13:13:22] VERBOSE[54510][C-00000001] pbx.c: Executing [200@internal:1] Dial("PJSIP/alice-00000000", "PJSIP/bob,6") in new stack
[Dec  7 13:13:22] VERBOSE[54510][C-00000001] app_dial.c: PJSIP/bob-00000001 is ringing
```

**入力するのは、名前の最初の三文字である。** 三文字が同じ人が複数いるときは、一人ずつ候補を読み上げて、選ばせる。入力が一つも当てはまらなければ、`dir-nomatch`（見つかりません）と案内して、最初に戻る。

名前の候補に出したくない内線は、メールボックスのオプションで除く。内線の名前は `voicemail.conf` の一つの欄で、ボイスメールの案内にも名前検索にも使われるので、人が読んで分かる名前にしておく。
