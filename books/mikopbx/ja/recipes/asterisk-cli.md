# `asterisk -rx` で登録と通話の状態を調べる

管理画面を開いて、メニューをたどって、状態の丸の色を確かめる。一度ならそれでよいが、電話機を十台設定している最中には、端末で一行打って結果を見たい。MikoPBX の中の Asterisk には、`asterisk -rx` でコマンドを送れる。

```console
$ docker exec mikopbx asterisk -rx 'core show uptime'
System uptime: 21 minutes, 9 seconds
Last reload: 5 seconds
```

`-r` は動いている Asterisk に接続する指定、`-x` は続くコマンドを一つ実行して終わる指定である。よく使うコマンドを、調べたいことごとに挙げる。

## 電話機が登録しているか

```console
$ docker exec mikopbx asterisk -rx 'pjsip show contacts'

  Contact:  <Aor/ContactUri..............................> <Hash....> <Status> <RTT(ms)..>
==========================================================================================

  Contact:  204/sip:204-0x55a6472678f0@172.17.0.4:33290    a4ee56be00 Avail         1.421
  Contact:  205/sip:205-0x5767103238f0@172.17.0.5:35681    8f484ee03d Avail         0.406

Objects found: 2
```

登録している電話機だけが並ぶ。目当ての内線がなければ、その電話機は登録できていない。`RTT` は電話機との往復の時間で、ここが数百ミリ秒を超えているなら、ネットワークの遅れを疑う。

内線ごとの状態を一覧にするなら、`pjsip list endpoints` を使う。

```console
$ docker exec mikopbx asterisk -rx 'pjsip list endpoints' | grep -E ' 20[4-6]/'
 Endpoint:  204/204                                              Not in use    0 of 1
 Endpoint:  205/205                                              Not in use    0 of 1
 Endpoint:  206/206                                              Not in use    0 of 1
```

`Not in use` は登録していて通話していない状態、`In use` は通話中、`Unavailable` は登録していない状態である。MikoPBX は一つの内線に、通常の接続のほか、TLS 用（`204-TLS`）と WebSocket 用（`204-WS`）の定義を作るので、`grep` で絞らないと一つの内線が三行になる。

## プロバイダーにつながっているか

```console
$ docker exec mikopbx asterisk -rx 'pjsip show registrations'

 <Registration/ServerURI..............................>  <Auth....................>  <Status.......>
==========================================================================================

 SIP-TRUNK-FDB13588-REG/sip:sip.example.com:5060         SIP-TRUNK-FDB13588-REG-AUTH  Registered        (exp. 101s)

Objects found: 1
```

## いま誰が話しているか

```console
$ docker exec mikopbx asterisk -rx 'core show channels'
Channel                                                          Location                         State   Application(Data)             
PJSIP/204-00000003                                               205@internal-users:21            Up      Dial(PJSIP/205/sip:205-0x57671
PJSIP/205-00000004                                               (None)                           Up      AppDial((Outgoing Line))      
2 active channels
1 active call
2 calls processed
```

再起動の前に通話がないことを確かめるなら、数だけを出す `core show channels count` が手軽である。

## キューに誰が入っているか

```console
$ docker exec mikopbx asterisk -rx 'queue show QUEUE-E3BF05D5'
QUEUE-E3BF05D5 has 0 calls (max unlimited) in 'linear' strategy (7s holdtime, 11s talktime), W:0, C:2, A:0, SL:0.0%, SL2:0.0% within 0s
   Members: 
      205 (Local/205@internal/n from hint:205@internal-hints) (ringinuse disabled) (Not in use) has taken 1 calls (last was 23 secs ago) (login was 92 secs ago)
      204 (Local/204@internal/n from hint:204@internal-hints) (ringinuse disabled) (Not in use) has taken 1 calls (last was 68 secs ago) (login was 92 secs ago)
   No Callers
```

## ある番号にかけると何が起きるか

```console
$ docker exec mikopbx asterisk -rx 'dialplan show 2500@applications'
[ Context 'applications' created by 'pbx_config' ]
  '_2500' =>        1. Answer()                                   [extensions.conf:189]
                    2. Gosub(dial_answer,${EXTEN},1)              [extensions.conf:190]
                    3. Wait(1)                                    [extensions.conf:191]
                    4. SayDigits(${CALLERID(num)})                [extensions.conf:192]
                    5. Wait(3)                                    [extensions.conf:193]
                    6. Hangup()                                   [extensions.conf:194]

-= 1 extension (6 priorities) in 1 context. =-
```

`dialplan show` に「番号@コンテキスト」を渡すと、その番号の手順が表示される。生成された `extensions.conf` を読むより早い。

## 対話で使う

続けて何度も調べるなら、Asterisk のコンソールに入る。

```console
$ docker exec -it mikopbx asterisk -r
```

コンソールではコマンドの途中で Tab を押すと候補が出る。抜けるときは `exit` と打つ。**`core stop now` のように Asterisk を止めるコマンドも、ここから実行できてしまう。** 調べるためのコマンドは `show` か `list` を含むものがほとんどなので、それ以外を打つときは、何が起きるかを確かめてからにする。

出力に色の制御文字が混ざって読みにくいときは、`asterisk -rx` の結果を `sed 's/\x1b\[[0-9;]*m//g'` に通すと取り除ける。
