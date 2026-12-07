# WebRTC

電話機のかわりに、Web ブラウザーで電話をかけたい。社内の画面に、「電話をかける」ボタンを置きたい。WebRTC は、ブラウザーに、通話の機能を組み込む仕組みで、Asterisk は、これを SIP の電話機の一種として受け入れられる。

ブラウザーは、UDP の SIP の電話機のようには、Asterisk に接続できない。そこで、二つの通信路を使う。

| 通信路 | 内容 |
|---|---|
| シグナリング | SIP を、WebSocket の上で流す（RFC 7118）。ブラウザーの JavaScript の SIP ライブラリ（SIP.js、JsSIP など）が、REGISTER や INVITE を組み立てて送る |
| 音声 | DTLS-SRTP で暗号化した RTP を、ICE（STUN、TURN）で見つけた経路で流す |

どちらも既定の PJSIP の設定には含まれていない。この章では Asterisk の側で、WebSocket の入口（HTTPS と `wss` の `transport`）と、WebRTC 用のエンドポイントを作り、WebSocket で SIP の登録ができるところまでを確かめる。

**ブラウザーの通話の音声は本書の環境では動かしていない。** 登録までは Python の WebSocket のクライアントで確かめた。ブラウザーによる音声の通話（ICE と DTLS-SRTP を使った媒体の流れ）は、確かめていない。
