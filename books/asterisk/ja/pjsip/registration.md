# 登録の確認

電話機の画面には「登録済み」と出ているのに、内線が鳴らない。電話機の表示を信じる前に、Asterisk の側で、電話機の居場所が本当に記録されているかを確かめる。

## `pjsip show contacts`: 登録された居場所を見る

alice と bob の電話機が登録したあとの状態を見る。

```console
$ asterisk -rx 'pjsip show contacts'

  Contact:  <Aor/ContactUri..............................> <Hash....> <Status> <RTT(ms)..>
==========================================================================================

  Contact:  alice/sip:alice-0x5f685e506d50@192.168.50.31:5 b3d9a7c0db NonQual        -nan
  Contact:  bob/sip:bob-0x634b997cb600@192.168.50.32:5060  e12c114c59 NonQual        -nan

Objects found: 2
```

左から、`AOR 名/Contact の URI`、Contact を区別するハッシュ、状態、応答時間（RTT）である。URI の列は幅が固定で、長い URI は右端が切れる。URI の `alice-0x…` の部分は、電話機（ここでは baresip）が名乗った値で、電話機の機種によって違う。

状態の `NonQual` は、この居場所の生死を Asterisk が確かめていないことを表す。確かめるには、`aor` に `qualify_frequency` を足す。Asterisk が指定した秒数ごとに SIP の `OPTIONS` を電話機へ送り、返事があれば生きていると判断する。

```console
$ sed -i '/^type=aor/a qualify_frequency=30' /etc/asterisk/pjsip.conf
$ asterisk -rx 'module reload res_pjsip.so'
Module 'res_pjsip.so' reloaded successfully.
$ asterisk -rx 'pjsip show contacts'

  Contact:  <Aor/ContactUri..............................> <Hash....> <Status> <RTT(ms)..>
==========================================================================================

  Contact:  alice/sip:alice-0x5f685e506d50@192.168.50.31:5 b3d9a7c0db NonQual        -nan
  Contact:  bob/sip:bob-0x634b997cb600@192.168.50.32:5060  e12c114c59 NonQual        -nan

Objects found: 2
```

**設定を反映しても、すでに登録済みの Contact の状態は `NonQual` のままである。** `qualify_frequency` は、Contact が登録された時点でその Contact に写される設定だからである。電話機が次に登録したときに `Avail` になる。ここでは電話機に登録し直させる。

```console
$ asterisk -rx 'pjsip show contacts'

  Contact:  <Aor/ContactUri..............................> <Hash....> <Status> <RTT(ms)..>
==========================================================================================

  Contact:  alice/sip:alice-0x5f685e5f6030@192.168.50.31:5 8862c5e402 Avail         0.850
  Contact:  bob/sip:bob-0x634b997c7030@192.168.50.32:5060  0b0a4ebda9 Avail         0.588

Objects found: 2
```

`Avail` は応答があったことを表す。電話機の電源やネットワークが切れて応答がなくなると、その Contact は `Unavail` になり、`pjsip show endpoints` の内線の状態も `Unavailable` に変わる。右端の数値は `OPTIONS` の往復にかかった時間（ミリ秒）である。

## `pjsip show endpoints`: 内線の状態を見る

```console
$ asterisk -rx 'pjsip show endpoints' | sed -n 12,30p

 Endpoint:  alice                                                Not in use    0 of inf
     InAuth:  alice/alice
        Aor:  alice                                              1
      Contact:  alice/sip:alice-0x5f685e5f6030@192.168.50. 8862c5e402 Avail         0.850

 Endpoint:  bob                                                  Not in use    0 of inf
     InAuth:  bob/bob
        Aor:  bob                                                1
      Contact:  bob/sip:bob-0x634b997c7030@192.168.50.32:5 0b0a4ebda9 Avail         0.588


Objects found: 2
```

内線の状態は `Unavailable`（居場所がない）、`Not in use`（居場所があり、通話中のチャンネルがない）、`In use`（通話中）である。`0 of inf` は、通話中のチャンネルの数と、許す上限の数である。

## 登録に失敗するとき

### パスワードが違う

パスワードの違う電話機が登録しようとすると、`full` ログに NOTICE が出る。

```console
$ tail -n 1 /var/log/asterisk/full
[Dec  7 12:42:28] NOTICE[46805] res_pjsip/pjsip_distributor.c: Request 'REGISTER' from '<sip:alice@192.168.50.10>' failed for '192.168.50.33:5060' (callid: c67e7c992d83e9b2) - Failed to authenticate
```

同じ行が何度も並ぶのは、電話機が登録をやり直し続けているからである。外部から総当たりで推測される攻撃も、この形でログに残る。[「セキュリティ」](../security/README.md)の章で、この行を使った対策を扱う。

### 同じ内線に二台目が登録する

`max_contacts=1` の `aor` に、別の電話機（別の Contact）が正しいパスワードで登録しようとすると、拒否される。

```console
$ tail -n 1 /var/log/asterisk/full
[Dec  7 12:42:32] WARNING[46805] res_pjsip_registrar.c: Registration attempt from endpoint 'alice' (192.168.50.33:5060) to AOR 'alice' will exceed max contacts of 1
$ asterisk -rx 'pjsip show contacts'

  Contact:  <Aor/ContactUri..............................> <Hash....> <Status> <RTT(ms)..>
==========================================================================================

  Contact:  alice/sip:alice-0x5f685e5f6030@192.168.50.31:5 8862c5e402 Avail         0.850
  Contact:  bob/sip:bob-0x634b997c7030@192.168.50.32:5060  0b0a4ebda9 Avail         0.588

Objects found: 2
```

電話機には `403 Forbidden` が返る。alice の既存の居場所はそのまま残る。電話機の電源を入れ直して、同じ内線に別の Contact で登録し直すような運用では、古い居場所が残っているあいだ、新しい登録が拒否される。`aor` に `remove_existing=yes` を書くと、古い居場所を押しのけて新しい登録を受け付ける。同じ内線を携帯電話と据え置きの電話機で同時に鳴らしたいなら、`max_contacts` を 2 以上にする。
