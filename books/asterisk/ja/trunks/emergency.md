# 緊急通報番号

110 や 119 のような緊急通報の番号は、押したら確実に外へ出なければならない。内線の番号の体系に紛れたり、外線の頭の `0` を付け忘れて、つながらなかったりしてはいけない。

## 緊急通報を最優先にする

緊急通報の番号を、頭の `0` なしで、そのまま外線へ渡すエクステンとして書く。完全一致のエクステンはパターンより優先されるので、ほかの型に邪魔されない。

```ini
; /etc/asterisk/extensions.conf
[internal]
exten => 100,1,Dial(PJSIP/alice,30)
exten => 200,1,Dial(PJSIP/bob,30)
exten => _0XXXXXXX,1,Dial(PJSIP/${EXTEN:1}@itsp,8)
 same => n,Hangup()

; 緊急通報。番号をそのまま事業者へ渡す
exten => 110,1,Dial(PJSIP/${EXTEN}@itsp,60)
 same => n,Hangup()
exten => 118,1,Dial(PJSIP/${EXTEN}@itsp,60)
 same => n,Hangup()
exten => 119,1,Dial(PJSIP/${EXTEN}@itsp,60)
 same => n,Hangup()
```

事業者の側にも番号を受けるエクステンを足して、確かめる。この `itsp` は実際の通報先ではなく、動作を確かめるための偽物である。

```ini
; itsp: /etc/asterisk/extensions.conf
[from-acme]
exten => _5550XXX,1,NoOp(acme から ${EXTEN})
 same => n,Answer()
 same => n,Playback(hello-world)
 same => n,Hangup()
exten => _11X,1,NoOp(緊急通報の試験 ${EXTEN})
 same => n,Answer()
 same => n,Playback(hello-world)
 same => n,Hangup()
```

```console
$ grep -E 'Executing|answered' /var/log/asterisk/full
[Dec  7 13:08:17] VERBOSE[53485][C-00000001] pbx.c: Executing [119@internal:1] Dial("PJSIP/alice-00000000", "PJSIP/119@itsp,60") in new stack
[Dec  7 13:08:17] VERBOSE[53485][C-00000001] app_dial.c: PJSIP/itsp-00000001 answered PJSIP/alice-00000000
$ grep -E 'NoOp' /var/log/asterisk/full
[Dec  7 13:08:17] VERBOSE[29261][C-00000001] pbx.c: Executing [119@from-acme:1] NoOp("PJSIP/acme-00000000", "緊急通報の試験 119") in new stack
```

alice が `119` を押すと、頭の `0` を付けずに、`119` のまま事業者へ届いた。

**この確認は決して実在する緊急通報の番号で行わない。** 動かした `119` は `itsp` という偽の事業者へ向かうよう、`Dial(PJSIP/${EXTEN}@itsp)` で、宛先を固定している。実在の事業者へつないだ PBX で試験すると、実際の通報先へ電話がかかってしまう。

## 運用で考えること

ダイヤルプランの書き方だけでは、緊急通報は成り立たない。

- 事業者がその契約で緊急通報の番号に対応しているかを確かめる。IP 電話の契約には、緊急通報の番号に対応しないものがある。
- 発信者の場所を、通報先に伝える必要がある。内線の電話機が建物のどこにあるかは PBX の側で記録しておかなければ、通報先に伝わらない。Asterisk には、場所の情報を扱う `res_geolocation` モジュールがあるが、使うには、事業者の対応が要る。
- 停電やインターネットの故障で、PBX が動かないときは、緊急通報を含むすべての電話が使えなくなる。緊急用に、PBX を介さない回線（携帯電話など）を残しておく。

この節の内容は本書の検証環境では動かせない（実際の通報先、場所の情報、事業者の対応）。コマンドと考え方だけを書いた。
