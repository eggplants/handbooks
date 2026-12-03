# ダイヤルプランアプリケーション: 番号に独自の処理を割り当てる

「この番号にかけたら、かけてきた内線の番号を読み上げる」。画面のフォームにはこういう設定の欄はない。だが Asterisk のダイヤルプランなら数行で書ける。ダイヤルプランアプリケーションは番号を一つ作り、その番号で動く処理を自分で書くための場所である。

[「内線を作って通話する」](../basics/first-call.md)で使ったエコーテスト（`10003246`）も、見本として入っているダイヤルプランアプリケーションである。

## アプリケーションを作る

メニューの「ダイヤルプランアプリケーション」で「新規追加」を押すと、二つのタブを持つフォームが開く。

「アプリケーションパラメータ」のタブでは、名前、番号（「アプリケーション呼び出し番号」）、「コードタイプ」を決める。コードタイプは処理を Asterisk のダイヤルプランで書く「Asteriskダイヤルプラン」か、PHP で書く「PHP-AGIスクリプト」かの選択である。

「プログラムコード」のタブに処理を書く。

![ダイヤルプランアプリケーションの「プログラムコード」のタブ。番号 2500 の処理をダイヤルプランで書いている](../images/screen-dialplan-app-code.png)

ダイヤルプランで書くときは、一行に一つの手順を、「優先度,アプリケーション」の形で書く。最初の行の優先度を `1`、続く行を `n` とする。

```text
1,Answer()
n,Gosub(dial_answer,${EXTEN},1)
n,Wait(1)
n,SayDigits(${CALLERID(num)})
n,Wait(3)
n,Hangup()
```

この例は電話に出て、1 秒待ち、かけてきた番号を一桁ずつ読み上げ、3 秒待って切る。

## 生成されるダイヤルプラン

保存すると、書いた手順は `extensions.conf` の `applications` というコンテキストに、番号の定義として書き出される。

```console
$ docker exec mikopbx grep -A5 '_2500,1' /etc/asterisk/extensions.conf
exten => _2500,1,Answer()
	same => n,Gosub(dial_answer,${EXTEN},1)
	same => n,Wait(1)
	same => n,SayDigits(${CALLERID(num)})
	same => n,Wait(3)
	same => n,Hangup()
```

Alice（204）の電話機から `2500` にかけると、チャネルがこのアプリケーションの中にいることが分かる。

```console
$ docker exec mikopbx asterisk -rx 'core show channels'
Channel                                                          Location                         State   Application(Data)             
PJSIP/204-00000001                                               2500@applications:5              Up      Wait(3)                       
1 active channel
1 active call
2 calls processed
```

## 通話履歴に「応答」と残す

**`Answer()` で電話に出ただけでは通話履歴には応答されなかった通話として残る。** MikoPBX の通話履歴は Asterisk の動作をそのまま写すのではなく、MikoPBX のダイヤルプランが要所で記録を付けることで作られている。`Answer()` の次に `Gosub(dial_answer,${EXTEN},1)` を置くと、そこで「応答した」という記録が付く。

二行目を省いたアプリケーションと、入れたアプリケーションにそれぞれかけると、通話履歴の `disposition` は次のように変わる。

| 二行目 | `disposition` | `totalBillsec` |
|---|---|---|
| なし | `NOANSWER` | 0 |
| `Gosub(dial_answer,${EXTEN},1)` | `ANSWERED` | 5 |

見本のアプリケーションはどれもこの行を含んでいる。新しく書くときは、見本を複製して書き換えると入れ忘れない。

## 番号として使う

作ったアプリケーションは、従業員やキューと同じように番号を持つ。IVR メニューの行き先にも、着信ルートの行き先にも、不在のときの転送先にも選べる。「営業時間の案内を流してから代表のキューにつなぐ」といった処理は、アプリケーションの最後を `Hangup()` ではなく `Goto(internal,2010,1)` のような内線への移動にすると書ける。
