# ヒントと内線の状態

alice の内線が通話中なのか、空いているのかを、Asterisk のほかの部分（電話機のランプ、ダイヤルプランの分岐）から知りたい。

## `hint`: 内線の番号にデバイスを結びつける

ダイヤルプランに、`exten => 内線の番号,hint,デバイス` と書くと、その内線の番号の状態が、デバイスの状態から作られる。

```ini
; /etc/asterisk/extensions.conf
[internal]
exten => 100,hint,PJSIP/alice
exten => 100,1,Dial(PJSIP/alice,20)
exten => 200,hint,PJSIP/bob
exten => 200,1,Dial(PJSIP/bob,20)
exten => 300,hint,PJSIP/carol&Custom:lunch
exten => 300,1,Dial(PJSIP/carol,20)
```

`300` のヒントは二つのデバイスを `&` でつなぎ、どちらかが使われていれば、使用中として扱う。`Custom:lunch` は、後で説明する、自分で状態を決めるデバイスである。

```console
$ asterisk -rx 'core show hints'

    -= Registered Asterisk Dial Plan Hints =-
100@internal                  : PJSIP/alice                                                   State:Idle            Presence:not_set         Watchers  1
200@internal                  : PJSIP/bob                                                     State:Idle            Presence:not_set         Watchers  1
300@internal                  : PJSIP/carol&Custom:lunch                                      State:Idle            Presence:not_set         Watchers  1
----------------
- 3 hints registered
```

三つのヒントが `Idle`（空き）である。`Watchers` は、そのヒントの状態の変化を、購読している相手の数である。電話機のランプや、ほかのモジュールが、数に入る。

## 通話中の状態の変化

alice が bob に電話して、bob が応答するまでの、状態の変化を見る。

```console
$ bash -c "asterisk -rx 'core show hints' | grep -E '^(100|200)'"
100@internal                  : PJSIP/alice                                                   State:InUse           Presence:not_set         Watchers  1
200@internal                  : PJSIP/bob                                                     State:Ringing         Presence:not_set         Watchers  1
```

```console
$ bash -c "asterisk -rx 'core show hints' | grep -E '^(100|200)'"
100@internal                  : PJSIP/alice                                                   State:InUse           Presence:not_set         Watchers  1
200@internal                  : PJSIP/bob                                                     State:InUse           Presence:not_set         Watchers  1
```

alice は呼び出している間も、通話中も `InUse` である。bob は、鳴っている間は `Ringing`（呼び出し中）、応答すると `InUse` になる。受付の電話機がこのヒントを購読していれば、同僚が電話中かどうかを、ランプで見られる。

内線の状態は `EXTENSION_STATE(200@internal)` で、ダイヤルプランからも読める。たとえば、`GotoIf($["${EXTENSION_STATE(200@internal)}" = "INUSE"]?busy)` のように、相手が話し中なら、別の処理へ分ける。

## `Custom:` デバイス: 自分で決める状態

電話機に結びつかない状態（「昼休み」「会議中」）を表したいときは、`Custom:名前` のデバイスを使う。値はダイヤルプランの `DEVICE_STATE(Custom:名前)` に `Set()` するか、CLI の `devstate change` で変える。

```console
$ asterisk -rx 'devstate change Custom:lunch INUSE'
Changing lunch to INUSE
$ bash -c "asterisk -rx 'core show hints' | grep -E '^300'"
300@internal                  : PJSIP/carol&Custom:lunch                                      State:InUse           Presence:not_set         Watchers  1
```

`300` のヒントは、carol の電話機が空いていても、`Custom:lunch` が `INUSE` なので、`InUse` になった。ランプで「昼休み」を表したいときに、このデバイスを使う。

```console
$ asterisk -rx 'devstate change Custom:lunch NOT_INUSE'
Changing lunch to NOT_INUSE
```

## 電話機のランプに出す

電話機がヒントの状態を表示するには、電話機がヒントを購読する必要がある。購読は、SIP の `SUBSCRIBE`（Event: `dialog`）で行い、Asterisk の側は、`res_pjsip_exten_state` が応える。`endpoint` の `allow_subscribe` は既定で有効で、購読する電話機の側に、監視する内線を設定する。本書の環境の電話機（baresip）は、この購読に対応しないので、ランプの表示は、動かして確かめていない。

ヒントの状態を、`Dial()` のオプションで、電話機の鳴らし方に使うこともできる。キューのメンバーの状態もデバイスの状態から作られる（[「キューの調整」](../queues/advanced.md)）。
