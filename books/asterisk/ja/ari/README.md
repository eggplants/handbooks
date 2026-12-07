# ARI

AGI はダイヤルプランの途中で、外のプログラムに、一つの通話の制御を任せる。一方、通話の全体（誰と誰をつなぐか、音声をどう流すか、会議をどう組むか）を、外のアプリケーションが決めたいことがある。コールセンターの画面、通話を使う Web サービス、独自の会議システムがそうである。ダイヤルプランの記述では書き切れない。

ARI（Asterisk REST Interface）は、そのための窓口である。Asterisk の機能を、HTTP の REST API として公開し、通話の出来事を、WebSocket で、外のアプリケーションに伝える。アプリケーションはどのプログラミング言語でも書ける。HTTP と WebSocket が使えればよい。

ARI の通話は Stasis（ステイシス）というアプリケーションに渡される。ダイヤルプランの `Stasis(アプリ名)` が実行されると、チャンネルが ARI の世界に移り、ダイヤルプランの処理は、アプリケーションが終わるまで止まる。アプリケーションは WebSocket で `StasisStart` の出来事を受け取り、REST API で、チャンネルを応答させ、音声を再生し、ブリッジにつなぎ、切る。

| 役割 | 窓口 | 例 |
|---|---|---|
| 命令を送る | REST API（HTTP） | `POST /ari/channels/{id}/answer` |
| 出来事を受ける | WebSocket | `StasisStart`、`PlaybackFinished`、`StasisEnd` |
| 通話を渡す | ダイヤルプランの `Stasis()` | `exten => 970,1,Stasis(hello)` |

この章では ARI を有効にして REST API を呼び、続けて、Python で、電話に応答して、音声を流す小さな Stasis アプリケーションを動かす。
