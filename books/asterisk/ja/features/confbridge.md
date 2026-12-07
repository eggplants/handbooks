# `ConfBridge()`: 会議室を作る

三人以上で話したい。電話会議の部屋を、番号でつくり、同じ番号に、全員が電話して参加する。

## 会議室に入る

```ini
; /etc/asterisk/extensions.conf
[internal]
exten => 900,1,ConfBridge(1234)
 same => n,Hangup()
```

`ConfBridge(1234)` は、`1234` という名前の会議室に、かけてきた人を参加させる。会議室は、最初の参加者が入ったときに作られ、最後の参加者が出たときに消える。

alice、bob、carol の三人が `900` に電話する。

```console
$ asterisk -rx 'confbridge list'
Conference Bridge Name           Users  Marked Locked Muted
================================ ====== ====== ====== =====
1234                                  3      0 No     No
$ asterisk -rx 'confbridge list 1234'
Channel                        Flags  User Profile     Bridge Profile   Menu             CallerID
============================== ====== ================ ================ ================ ================
PJSIP/alice-00000000                  default_user     default_bridge   default_menu     alice
PJSIP/bob-00000001                    default_user     default_bridge   default_menu     bob
PJSIP/carol-00000002                  default_user     default_bridge   default_menu     carol
```

会議室 `1234` に三人が参加している。`User Profile`、`Bridge Profile`、`Menu` は、参加者に適用されている、`confbridge.conf` のプロファイルである。

## プロファイル

`confbridge.conf` には設定の組（プロファイル）を、三種類書く。

| 種類 | 既定の名前 | 内容 |
|---|---|---|
| 会議室（`bridge`） | `default_bridge` | 会議室の設定。録音、最大の人数、ミキシングの方式など |
| 参加者（`user`） | `default_user` | 参加者の設定。管理者か、ミュートで入るか、保留音を聞くか |
| メニュー（`menu`） | `default_menu` | 参加者が、会議中にボタンで使うメニュー（ミュート、人数の確認など） |

`ConfBridge(会議室の名前,会議室のプロファイル,参加者のプロファイル,メニュー)` のように、プロファイルを指定する。省くと、`default_*` が使われる。

## 会議室の案内をなくす（24.0.0 の新機能）

会議室は参加や退出を、全員に音声で知らせるために、案内用のチャンネル（`CBAnn`）を持つ。24.0.0 で、会議室のプロファイルに `announcements` が加わった。`no` にすると、会議全体への案内を流さなくなり、案内用のチャンネルとスレッドが、会議室ごとに一つ減る。既定の `yes` がこれまでの動作である。

```console
$ asterisk -rx 'core show channels'
Channel                                                          Location                         State   Application(Data)
CBAnn/1234-00000000;1                                            s@default:1                      Up      (None)
CBAnn/1234-00000000;2                                            s@default:1                      Up      (None)
PJSIP/alice-00000000                                             900@internal:1                   Up      ConfBridge(1234)
PJSIP/bob-00000001                                               900@internal:1                   Up      ConfBridge(1234)
PJSIP/carol-00000002                                             900@internal:1                   Up      ConfBridge(1234)
5 active channels
3 active calls
3 calls processed
```

既定の会議室 `1234` には参加者三人のチャンネルのほかに、案内用の `CBAnn/1234-…;1` と `;2` がある（`5 active channels`）。

```ini

[quiet_bridge](default_bridge)
type=bridge
announcements=no
```

```ini

exten => 901,1,ConfBridge(1235,quiet_bridge)
 same => n,Hangup()
```

```console
$ asterisk -rx 'confbridge list'
Conference Bridge Name           Users  Marked Locked Muted
================================ ====== ====== ====== =====
1235                                  2      0 No     No
$ asterisk -rx 'core show channels' | tail -n 4
PJSIP/bob-00000004                                               901@internal:1                   Up      ConfBridge(1235,quiet_bridge)
2 active channels
2 active calls
5 calls processed
```

`quiet_bridge` の会議室 `1235` では、参加者のチャンネルだけが残り、`CBAnn` がない（`2 active channels`）。会議室を多数動かす PBX ではチャンネルとスレッドの数を減らせる。

## 管理者と会議室を制御するコマンド

参加者は `confbridge` コマンドで、CLI から操作できる（ミュート、退出させる、会議室を施錠する）。参加者の管理にはユーザープロファイルの `admin=yes`、`marked=yes` を使う。管理者が来るまで会議を始めない（`wait_marked`）設定もある。これらは動かして確かめていない。
