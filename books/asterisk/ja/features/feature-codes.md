# 通話中の機能コード

通話の最中に、電話機の「転送」ボタンがなくても、ダイヤルのボタンで、通話の転送や駐車をしたい。`features.conf` に、通話中に押すボタンの並びと、その機能を書く。

## 組み込みの機能を確かめる

```console
$ asterisk -rx 'features show'
Builtin Feature           Default Current
---------------           ------- -------
Pickup                    *8      *8
Blind Transfer            #       #
Attended Transfer
Disconnect Call           *       *
Park Call
One Touch MixMonitor

Dynamic Feature           Default Current
---------------           ------- -------
(none)

Feature Groups:
---------------
(none)
```

組み込みの機能はピックアップ（`*8`）、ブラインド転送（`#`）、切断（`*`）、アテンド転送、通話の駐車、ワンタッチ録音である。このうち、ボタンの並びが決まっているのは、ピックアップと、ブラインド転送、切断の三つだけである。残りは `features.conf` の `[featuremap]` に書いて、並びを割り当てる。

`features.conf` の `[featuremap]` に、機能と、ボタンの並びの組を書く。

```ini
; /etc/asterisk/features.conf
[featuremap]
parkcall => #72
blindxfer => #1
```

| 項目 | 既定 | 内容 |
|---|---|---|
| `blindxfer` | `#` | ブラインド転送（相手の応答を待たずに、通話を渡す） |
| `atxfer` | なし | アテンド転送（相手が応答するのを確かめてから、通話を渡す） |
| `disconnect` | `*` | 通話を切る |
| `parkcall` | なし | 通話を駐車する（[「コールパーキング」](parking.md)） |
| `automixmon` | なし | 通話を録音する（ワンタッチ録音） |

`blindxfer` の既定の `#` はほかのボタンの並び（`#72` など）と、頭の `#` が同じで、紛らわしい。ここでは、`#1` に変えた。

```console
$ sed -i 's/^\[featuremap\]$/[featuremap]\nparkcall => #72\nblindxfer => #1/' /etc/asterisk/features.conf
$ asterisk -rx 'core reload'
```

```console
$ asterisk -rx 'features show' | head -n 8
Builtin Feature           Default Current
---------------           ------- -------
Pickup                    *8      *8
Blind Transfer            #       #1
Attended Transfer
Disconnect Call           *       *
Park Call                         #72
One Touch MixMonitor
```

`Blind Transfer` が `#1` に、`Park Call` が `#72` になった。

## `Dial()` のオプションで許可する

機能コードは `features.conf` に書くだけでは使えない。**通話をつなぐ `Dial()` に、使ってよい機能を、オプションで指定する。** オプションは機能と、その機能を使える側（かけた側か、かけられた側か）を、大文字と小文字で分ける。

| 機能 | かけられた側 | かけた側 |
|---|---|---|
| 転送（`blindxfer`、`atxfer`） | `t` | `T` |
| 駐車（`parkcall`） | `k` | `K` |
| 切断（`disconnect`） | `h` | `H` |
| 録音（`automixmon`） | `x` | `X` |

`Dial(PJSIP/bob,20,kKtT)` と書くと、bob とかけた側の両方が、駐車と転送を使える。

## 電話機の転送ボタンとの違い

IP 電話機には、自分で通話を転送する機能（`REFER` というメッセージで、PBX に、転送を依頼する）がある。電話機の転送ボタンは機能コードとは別の仕組みで、`Dial()` のオプションに関係なく動く。機能コードは転送ボタンのない電話機や、アナログ電話機を使うときに役に立つ。

機能コードを使う通話の例は、次の[「コールパーキング」](parking.md)で動かす。
