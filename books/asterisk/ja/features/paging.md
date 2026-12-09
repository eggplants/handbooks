# ページング

事務所の全員の電話機のスピーカーから、一斉に呼びかけたい。「会議室に集まってください」のように、返事を求めない放送である。

## `Page()`: 複数の電話に一斉に流す

`Page(宛先&宛先...)` は、宛先すべてを呼び出し、応答した電話に、かけた人の声を一方向で流す。電話機の側が鳴らさず、自動で応答する（オートアンサー）設定にしてあれば、放送のように聞こえる。

```ini
; /etc/asterisk/extensions.conf
[internal]
exten => 710,1,Page(PJSIP/bob&PJSIP/carol)
 same => n,Hangup()
```

alice が `710` に電話をかけると、bob と carol が自動で応答する。

```console
$ asterisk -rx 'core show channels'
Channel                                                          Location                         State   Application(Data)
PJSIP/alice-00000000                                             710@internal:1                   Up      ConfBridge(319739287)
CBAnn/319739287-00000000;2                                       s@default:1                      Up      (None)
CBAnn/319739287-00000000;1                                       s@default:1                      Up      (None)
PJSIP/bob-00000001                                               s@internal:1                     Up      ConfBridge(319739287)
PJSIP/carol-00000002                                             s@internal:1                     Up      ConfBridge(319739287)
5 active channels
1 active call
1 call processed
$ asterisk -rx 'confbridge list'
Conference Bridge Name           Users  Marked Locked Muted
================================ ====== ====== ====== =====
319739287                             3      1 No     No
```

`Page()` の中身は会議室である。`ConfBridge(319739287)` のように、自動で名前をつけた会議室を作り、alice と、呼び出された bob、carol が参加する。alice は会議室を作った人（`Marked` が 1）である。`CBAnn` は、会議室の案内を流す内部のチャンネルである。

`Page()` は、宛先の電話機に、自動で応答させるための SIP のヘッダー（`Alert-Info` や `Call-Info`）を付けない。SIP のメッセージを調べても、これらのヘッダーはなかった。放送として聞こえるかどうかは、宛先の電話機の側の設定（自動応答）で決まる。自動応答にしていない電話機は、ふつうの着信として鳴る。

## オプション

`Page()` の第二引数にオプションを並べる。

| オプション | 内容 |
|---|---|
| `d` | 全二重にする。宛先の電話機の声も、かけた人に聞こえる。既定は一方向である |
| `i` | 宛先の電話機が、呼び出しを別の番号へ転送しようとしても、無視する |
| `q` | かけた人に、ビープ音を鳴らさない |
| `r` | 放送を、ファイルに録音する |
| `s` | デバイスの状態が、使用中でない（`NOT_INUSE`）宛先にだけ、発信する |
| `A(x)` | 宛先の全員に、先に案内（`x`）を再生する |

`Page()` の第三引数は呼び出しを続ける秒数である。オプションの全体は `core show application Page` に書かれている。

## 使いどころ

ページング用の宛先は、番号ごと、または、フロアごとに、一つのコンテキストにまとめておく。誰がどの放送の番号を使えるのかを制限する（[「セキュリティ」](../security/README.md)）。**放送は宛先すべての電話機から、周りの人に聞こえる。** 個人の通話の内容や、誤った放送が、全員に聞こえる。権限のある内線のコンテキストにだけ、ページングの番号を置く。
