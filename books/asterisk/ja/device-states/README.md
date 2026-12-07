# デバイスの状態

受付の電話機の画面に、同僚の内線がいま通話中か、空いているかを表示したい。BLF（Busy Lamp Field）と呼ばれる、ランプの機能である。このランプの元になるのが、Asterisk の「デバイスの状態」と「内線の状態（ヒント）」である。

デバイスの状態は `PJSIP/alice` のような、一つのチャンネルの、いまの様子を表す。主な値は六つあり、使われていない（`NOT_INUSE`）、通話中（`INUSE`）、話し中（`BUSY`）、呼び出し中（`RINGING`）、到達できない（`UNAVAILABLE`）、無効（`INVALID`）である。内線の番号ごとに、どのデバイスの状態を見るかを、ダイヤルプランに書く。これが、ヒント（hint）である。

デバイスの状態は次の関数で読める。

```console
$ asterisk -rx 'dialplan eval function DEVICE_STATE(PJSIP/alice)'
Return Value: Success (0)
Result: NOT_INUSE
```

電話機が登録済みで通話がなければ、`NOT_INUSE` が返る。
