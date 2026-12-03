# カンファレンス: 会議室を作る

三人以上で話したいとき、一人ずつ転送でつないでいくのは手間がかかる。カンファレンスは同じ番号にかけた人が全員つながる会議室である。予約はいらず、番号を知っている人がかければ、その時点で会議室に入る。

## 会議室を作る

メニューの「カンファレンス」で「会議室を追加」を押す。項目は三つしかない。

| 項目 | 内容 |
|---|---|
| 会議室名 | 一覧に出る名前 |
| 番号 | 会議室の番号 |
| 会議 PIN コード | 入室のときに押させる暗証番号。空なら誰でも入れる |

見本のデータには番号 1111 の「Main conference room」が入っている。

## 入っている人を確かめる

Alice（204）と Carol（206）が 1111 にかけた状態で、会議室の一覧を見る。

```console
$ docker exec mikopbx asterisk -rx 'confbridge list'
Conference Bridge Name           Users  Marked Locked Muted
================================ ====== ====== ====== =====
1111                                  2      0 No     No
```

会議室の番号を付けると、入っている人のチャネルが並ぶ。

```console
$ docker exec mikopbx asterisk -rx 'confbridge list 1111'
Channel                        Flags  User Profile     Bridge Profile   Menu             CallerID
============================== ====== ================ ================ ================ ================
PJSIP/204-0000000f                    default_user     default_bridge   default_menu     Conference_Room
PJSIP/206-00000010                    default_user     default_bridge   default_menu     Conference_Room
```

## 外線から会議室に入れる

会議室も番号の一つなので、着信ルートや IVR メニューの行き先に選べる。外線から入れる会議室には PIN コードを設定しておく。**PIN コードのない会議室を外線の行き先にすると、その番号にかけた人は誰でも会議に入れる。**
