# SRTP: 音声を暗号化する

SIP を TLS で包んでも、音声（RTP）は平文のまま流れる。通話の内容を守るには、音声を SRTP で暗号化する。

## `media_encryption=sdes`: 音声を暗号化する

`endpoint` に `media_encryption` を書く。値は `no`（暗号化しない、既定）、`sdes`、`dtls` である。`sdes` は、SRTP の鍵を SIP のメッセージのなかの SDP に載せて交換する方式で、公式のヘルプは、鍵が漏れないよう、暗号化された SIP の経路（TLS）と併せて使うよう求めている。`dtls` は WebRTC で使う方式で、[「Asterisk を WebRTC に対応させる」](../webrtc/config.md)で扱う。

alice の `endpoint` に `sdes` を指定する。

```console
$ sed -i '0,/^type=endpoint/s//type=endpoint\nmedia_encryption=sdes/' /etc/asterisk/pjsip.conf
$ asterisk -rx 'module reload res_pjsip.so'
Module 'res_pjsip.so' reloaded successfully.
```

alice の電話機に、SRTP（SDES）を使う設定で、TLS で登録し直させる。601 に発信して、`Wait()` で通話を保つあいだに、SIP のメッセージを調べる。

```console
$ bash -c "grep -E '^(m=audio|a=crypto)' /var/log/asterisk/full | sed 's/inline:.*/inline:…/'"
m=audio 10092 RTP/AVP 0 8 101
a=crypto:1 AES_CM_128_HMAC_SHA1_80 inline:…
m=audio 10092 RTP/AVP 0 8 101
a=crypto:1 AES_CM_128_HMAC_SHA1_80 inline:…
m=audio 17004 RTP/AVP 0 101
a=crypto:1 AES_CM_128_HMAC_SHA1_80 inline:…
$ asterisk -rx 'pjsip show channelstats' | grep alice
          alice-00000000     00:00:03 ulaw      154       0    0   0.000      0       0    0   0.001   0.000
```

電話機の INVITE にも、Asterisk の応答にも、`a=crypto` の行がある。`AES_CM_128_HMAC_SHA1_80` は暗号化の方式で、`inline:` のあとがこの通話の鍵である（ここでは省いた）。鍵が SDP に載るので、TLS がなければ、SIP のメッセージを盗み見る人に、鍵が見えてしまう。

`pjsip show channelstats` の受信側（`Receive`）の `Count` は 0 ではない。SRTP を使う `endpoint` では `direct_media` の対象外になり、音声が Asterisk を通る。電話機どうしが直接やり取りする場合、Asterisk は鍵を持てないので、暗号化を扱えないためである。

## 暗号化できない電話機が発信したとき

alice の `endpoint` が `sdes` を要求しているのに、alice の電話機が SRTP を使えない設定だったらどうなるか。

```console
$ grep -E 'ERROR|^SIP/2.0 4' /var/log/asterisk/full | cut -c1-150
SIP/2.0 401 Unauthorized
[Dec  7 12:52:26] ERROR[49528] res_pjsip_session.c:  alice: Couldn't negotiate stream 0:audio-0:audio:sendrecv (nothing)
SIP/2.0 488 Not Acceptable Here
```

通話は `488 Not Acceptable Here` で拒否され、ログに `Couldn't negotiate stream` が出る。暗号化できない電話機とも通話させたいときは、`media_encryption_optimistic=yes` を足す。暗号化できるときは暗号化し、できなければ、暗号化せずに通話を続ける。

```console
$ sed -i '0,/^media_encryption=sdes/s//media_encryption=sdes\nmedia_encryption_optimistic=yes/' /etc/asterisk/pjsip.conf
$ asterisk -rx 'module reload res_pjsip.so'
Module 'res_pjsip.so' reloaded successfully.
```

```console
$ asterisk -rx 'core show channels' | grep -E 'alice|active channel'
PJSIP/alice-00000001                                             601@internal:2                   Up      Wait(10)
1 active channel
$ grep -c 'a=crypto' /var/log/asterisk/full
0
```

通話は成立し、`a=crypto` は 0 行である。暗号化できなかったので、この通話の音声は平文である。**`media_encryption_optimistic=yes` は、暗号化されない通話を黙って許す。** 暗号化を必須にしたい PBX では使わない。

## 暗号化する側としない側のあいだの通話

暗号化の設定は `endpoint` ごとにある。alice（SRTP）と bob（暗号化なし）が通話すると、どうなるか。alice の電話機を SRTP の設定で登録し直して、bob から alice に電話する。

```console
$ asterisk -rx 'bridge show all' | tail -n 1
852cd4d5-b864-4c54-86fd-15075779fcd1 <unknown>                                2 basic           simple_bridge   00:00:03
$ asterisk -rx 'pjsip show channelstats' | grep -E 'alice|bob'
 852cd4d5 alice-00000003     00:00:03 ulaw      157       0    0   0.000    152       0    0   0.001   0.000
 852cd4d5 bob-00000002       00:00:03 ulaw      152       0    0   0.000    157       0    0   0.001   0.000
```

通話は成立している。Asterisk は alice との区間では SRTP、bob との区間では平文の RTP と、区間ごとに別の方式で音声を受け渡している。**暗号化は電話機と Asterisk のあいだの区間ごとに行われる。** bob の側が平文であれば、alice の側を SRTP にしても、Asterisk の内側と bob の側では、音声が暗号化されていない。通話の全区間を守るには、全部の `endpoint` で `media_encryption` を指定し、`media_encryption_optimistic` を使わない。
