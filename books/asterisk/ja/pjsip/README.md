# 電話機をつなぐ

机の上の IP 電話機（SIP 電話機）に、Asterisk のアドレスとユーザー名、パスワードを入れる。それだけで内線が鳴るようになる。電話機は、自分がいまどこにいるのかを Asterisk に知らせ、Asterisk はその場所へ電話をつなぐ。この「知らせる」操作を登録（REGISTER）と呼ぶ。

![alice と bob の電話機が Asterisk に登録し、alice が bob に発信するまでの四つの段階](../images/pjsip-flow.svg)

alice の電話機は起動すると Asterisk に「alice は `192.168.50.31` にいる」と知らせる（図の 1）。bob の電話機も同じように登録する（図の 2）。Asterisk はこれらの居場所を AOR（Address of Record）と呼ぶ入れ物に記録する。alice が `200` を押すと、Asterisk に発信が届き（図の 3）、Asterisk はダイヤルプランで `200` に対応する宛先として `bob` を知り、bob の AOR に記録された居場所へ発信をつなぐ（図の 4）。電話機は相手の居場所を知らなくてよい。居場所は、Asterisk が AOR に持っている。

Asterisk が SIP を扱うモジュールは `chan_pjsip` である。SIP の処理を PJSIP というライブラリに任せており、設定ファイルは `pjsip.conf` を使う。以前の SIP のモジュール `chan_sip`（設定ファイルは `sip.conf`）は 21 で削除された。インターネットで見つかる古い解説の `sip.conf` の設定は、24 では使えない。
