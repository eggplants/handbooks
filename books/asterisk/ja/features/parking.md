# コールパーキング

電話に出た人が「担当の者を呼びます」と言って、通話を待たせ、別の席の電話で受け直したい。通話を一時的に預けて、別の電話から取り出せるのが、コールパーキングである。

## 駐車の場所（パーキングロット）

駐車した通話は番号のついた場所（スペース）に預けられる。場所の集まりをパーキングロットと呼ぶ。既定のロットは次のとおりである。

```console
$ asterisk -rx 'parking show'

Parking General Options
-----------------------
Dynamic Parking     :  no

Parking Lot: default
--------------------------------------------------------------------------
Parking Extension   :  700
Parking Context     :  parkedcalls
Parking Spaces      :  701-720
Parking Time        :  45 sec
Comeback to Origin  :  yes
Comeback Context    :  parkedcallstimeout (comebacktoorigin=yes, not used)
Comeback Dial Time  :  30 sec
MusicOnHold Class   :
Enabled             :  yes
Dynamic             :  no
```

| 項目 | 内容 |
|---|---|
| `Parking Extension` | 通話を駐車させるときにダイヤルする番号（700） |
| `Parking Spaces` | 預けた通話の番号の範囲（701 から 720） |
| `Parking Time` | 預けておける時間（45 秒）。過ぎると、駐車した人へ、通話が戻される |
| `Comeback to Origin` | `yes` は、時間が過ぎたら、通話を駐車した人の電話へ戻す |

ロットは `res_parking.conf`（サンプルでは `res_parking.conf.sample`）で変える。`parkingtime`、`parkpos`（スペースの範囲）、`parkext`（駐車の番号）を書く。

## 一段階で駐車する

alice が bob に電話し、bob が出る。bob は alice を駐車するために、通話中に `#72`（`parkcall`）を押す。`Dial()` に、かけられた側の駐車を許す `k` を付けておく。

```console
$ sed -i 's/^\[featuremap\]$/[featuremap]\nparkcall => #72/' /etc/asterisk/features.conf
```

```ini
; /etc/asterisk/extensions.conf
[internal]
include => parkedcalls
exten => 200,1,Dial(PJSIP/bob,20,kK)
 same => n,Hangup()
exten => 700,1,Park()
```

`include => parkedcalls` は、駐車した通話を取り出すための、`parkedcalls` コンテキストの番号（701 から 720）を、`[internal]` から呼べるようにする。`700` の `Park()` は通話を、ダイヤルして直接、駐車するためのエクステンである。

```console
$ bash -c "grep -E 'Parking' /var/log/asterisk/full | sed 's/.*parking_bridge.c: //'"
Parking 'PJSIP/alice-00000000' in 'default' at space 701
$ asterisk -rx 'core show channels'
Channel                                                          Location                         State   Application(Data)
PJSIP/alice-00000000                                             200@internal:1                   Up      Dial(PJSIP/bob,20,kK)
1 active channel
1 active call
1 call processed
$ asterisk -rx 'bridge show all'
Bridge-ID                            Name                                 Chans Type            Technology      Duration
57f48102-2302-4b38-918c-9ce540a85cb9 default                                  1 parking         holding_bridge  00:00:04
```

`Parking 'PJSIP/alice-…' in 'default' at space 701` と出て、alice がスペース 701 に預けられた。alice の通話は、`Type` が `parking` のブリッジ（`holding_bridge`）に入り、保留音を聞いている。bob は駐車した時点で、通話から離れた。

## 取り出す

carol が `701` に電話をかけると、預けられた通話を引き取る。

```console
$ asterisk -rx 'core show channels'
Channel                                                          Location                         State   Application(Data)
PJSIP/alice-00000000                                             200@internal:1                   Up      Dial(PJSIP/bob,20,kK)
PJSIP/carol-00000002                                             701@internal:1                   Up      ParkedCall(default,701)
2 active channels
2 active calls
2 calls processed
$ asterisk -rx 'bridge show all'
Bridge-ID                            Name                                 Chans Type            Technology      Duration
2ab5656a-4c1c-405b-95ab-cffef230d203 <unknown>                                2 basic           simple_bridge   00:00:03
57f48102-2302-4b38-918c-9ce540a85cb9 default                                  0 parking         holding_bridge  00:00:07
```

carol のチャンネルが `ParkedCall(default,701)` を実行して、alice とつながった。`parking` のブリッジは空になり、alice と carol が通常のブリッジに入っている。

**駐車した通話は `Parking Time` を過ぎると、駐車した人へ戻される。** 取り出す人が決まらないまま、時間が過ぎると、通話は、駐車した電話に戻って鳴る。駐車した人がいなければ（切っていれば）、通話は切れる。駐車したあと、取り出す人へ、駐車先の番号（701）を口頭で伝える運用が普通である。

## 駐車の状態を表示する

電話機に、駐車の状態（空いているスペース、使用中のスペース）をランプで見せたいときは、`res_parking.conf` の `parkinghints = yes` を使う。スペースごとに、状態のヒントを作る（[「ヒントと内線の状態」](../device-states/hints.md)）。この設定は動かして確かめていない。
