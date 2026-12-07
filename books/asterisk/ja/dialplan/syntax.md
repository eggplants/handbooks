# コンテキスト、エクステン、プライオリティ

`extensions.conf` を開くと、`[internal]` のような見出しと、`exten => 600,1,Answer()` のような行が並んでいる。この二つの書き方を読み取れれば、ダイヤルプランの大半は読める。

## コンテキスト: `[名前]`

`[名前]` で始まる、次の `[` までの範囲が一つのコンテキストである。コンテキストはエクステンを入れる箱で、電話機の `endpoint` の `context=` に書いた名前が、その電話機の処理を始める箱になる。alice と bob の `endpoint` は `context=internal` なので、二人からかかった電話は `[internal]` から処理される。

`[general]` と `[globals]` は特別な名前である。`[general]` は、ダイヤルプラン全体の設定を、`[globals]` は、グローバル変数を書く。これらはエクステンを入れる箱としては使わない。

箱を分ける理由は電話の出どころによって、できることを変えるためである。たとえば、内線には外線への発信を許し、外線からの着信には許さないなら、それぞれ別のコンテキストに入れる。

## エクステン: 番号と処理

コンテキストの中の `exten => 番号,プライオリティ,アプリケーション(引数)` の行がエクステンの一行である。番号は数字のほか、`s`、`i`、`t`、`h` のような決まった名前や、番号の型（次の[「パターンマッチング」](patterns.md)）を書く。

## プライオリティ: 実行する順番

同じ番号の行はプライオリティの小さいほうから順に実行される。プライオリティは 1 から始める。数字を書くかわりに、次の三つの書き方がある。

- `n`: 一つ前の行の次の番号（next）
- `same =>`: 一つ前の行と同じ番号のエクステン（行頭の `exten => 600,` を繰り返さない）
- `n(名前)`: 次の番号に、名前（ラベル）を付ける。あとで `Goto()` の行き先に使う

次の三つは、どれも同じ処理を書いたものである。

```ini
; /etc/asterisk/extensions.conf
[internal]
exten => 600,1,Answer()
exten => 600,2,Playback(hello-world)
exten => 600,3,Hangup()

exten => 601,1,Answer()
exten => 601,n,Playback(hello-world)
exten => 601,n,Hangup()

exten => 602,1,Answer()
 same => n,Playback(hello-world)
 same => n,Hangup()
```

```console
$ asterisk -rx 'dialplan reload'
Dialplan reloaded.
$ asterisk -rx 'dialplan show internal'
[ Context 'internal' created by 'pbx_config' ]
  '600' =>          1. Answer()                                   [extensions.conf:3]
                    2. Playback(hello-world)                      [extensions.conf:4]
                    3. Hangup()                                   [extensions.conf:5]
  '601' =>          1. Answer()                                   [extensions.conf:7]
                    2. Playback(hello-world)                      [extensions.conf:8]
                    3. Hangup()                                   [extensions.conf:9]
  '602' =>          1. Answer()                                   [extensions.conf:11]
                    2. Playback(hello-world)                      [extensions.conf:12]
                    3. Hangup()                                   [extensions.conf:13]

-= 3 extensions (9 priorities) in 1 context. =-
```

`dialplan show` は、読み込まれたダイヤルプランを出す。`n` も `same` も数字のプライオリティに展開されて、三つのエクステンが同じ形になった。行の右端の `[extensions.conf:3]` は、その行が書かれたファイルと行番号である。`n` を使うと、行を途中に足すときに、後ろの番号を振り直さずに済む。普通のダイヤルプランは `exten => 番号,1,...` と `same => n,...` の組み合わせで書く。

## アプリケーションの引数

アプリケーションの引数はカンマで区切って並べる。どんな引数を取るかは CLI で調べられる。

```console
$ asterisk -rx 'core show application Hangup' | head -n 14

  -= Info about Application 'Hangup' =-

[Synopsis]
Hang up the calling channel.

[Provided By]
builtin

[Since]
13.8.0

[Description]
This application will hang up the calling channel.
```

`core show application <名前>` は、アプリケーションの説明と、引数の一覧を出す。`core show applications` は、すべてのアプリケーションを一覧する。関数は `core show function`、`core show functions` で同じように調べられる。

## 番号が見つからないとき

ダイヤルプランにない番号をダイヤルすると、Asterisk は、そのコンテキストに番号がないことを理由に、電話を拒否する。

```console
$ grep -E 'rejected|WARNING|NOTICE' /var/log/asterisk/full | cut -c1-170
[Dec  7 12:53:28] NOTICE[49856] res_pjsip_session.c:  alice: Call (UDP:192.168.50.31:5060) to extension '999' rejected because extension not found in context 'internal'.
```

ログに、`extension not found in context 'internal'` が出ている。電話機には、`404` が返る。**ダイヤルプランの書き間違いで、番号が見つからなくなったときは、このログから、どのコンテキストを探したのかが分かる。** 探したコンテキストが期待と違うなら、`pjsip.conf` の `context=` を疑う。
