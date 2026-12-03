# MikoPBX とはなにか

MikoPBX は Asterisk を中核にした PBX を、ブラウザの管理画面から設定して運用するためのオープンソースのソフトウェアである。Alexey Portnov と Nikolay Beketov が開発を始め、現在は [mikopbx/Core](https://github.com/mikopbx/Core) で開発が続いている。管理画面と設定の生成は PHP（Phalcon フレームワーク）で書かれていて、ライセンスは GPL-3.0-or-later である。

配布の形は三つある。一つめは MikoPBX だけを動かすための小さな Linux ディストリビューションで、ISO イメージを実機や仮想マシンに入れて使う。二つめは Docker のイメージ、三つめは AWS や Google Cloud などのクラウド向けのイメージである。本書では Docker のイメージを使う。

## 設定はデータベースに入り、設定ファイルは生成される

管理画面で保存した内容は、SQLite のデータベース（`/cf/conf/mikopbx.db`）に入る。MikoPBX はその内容から `/etc/asterisk/` の設定ファイルを書き出す。例えば、内線 204 の従業員 Alice を管理画面で作ると、`pjsip.conf` に次の定義が現れる。

```console
$ docker exec mikopbx grep -A5 '^\[204\](endpoint-auto)' /etc/asterisk/pjsip.conf
[204](endpoint-auto)
callerid = Alice <204>
aors = 204
auth = 204-AUTH
outbound_auth = 204-AUTH
dtmf_mode = auto
```

**`/etc/asterisk/` のファイルを直接書き換えても、次に設定が生成されたときに上書きされる。** 生成される内容に手を加えたいときは、管理画面の「システムファイルのカスタマイズ」を使う（[「システムファイルのカスタマイズ: 生成される設定に手を加える」](../system/custom-files.md)）。

## 一緒に動いているもの

MikoPBX のコンテナの中では、Asterisk のほかに次のプログラムが動いている。

| プログラム | 役割 |
|---|---|
| Asterisk | 通話をつなぐ。SIP の処理には PJSIP を使う |
| Nginx と PHP-FPM | 管理画面と REST API を提供する |
| Redis | キャッシュとセッションを保持する |
| Beanstalkd | 設定の反映などの処理を、バックグラウンドのワーカーに渡す |
| Fail2Ban | 認証に失敗し続けるアドレスを見つけて遮断する |
| monit | 上のプログラムを監視し、止まっていれば起動し直す |

どれも MikoPBX が設定して起動するので、個別に設定する必要はない。問題を調べるときに名前を見かけるので、役割だけ知っておけば足りる。

## できること

基本の機能は無料で使える。本書で扱うのは次の機能である。

- 内線と、不在のときの転送（[「従業員: 内線番号と転送を設定する」](../telephony/employees.md)）
- 複数人で着信を受けるキューと、音声案内による振り分け（[「テレフォニー」](../telephony/README.md)）
- 外線との接続と、着信と発信の振り分け（[「ルーティング」](../routing/README.md)）
- 通話の録音と履歴（[「通話履歴: 記録と録音を調べる」](../telephony/cdr.md)）
- アクセスの制限と、総当たりの試行の遮断（[「ネットワークとファイアウォール」](../network/README.md)）
- 外部のプログラムから操作するための REST API（[「API キー: REST API を呼び出す」](../system/api-keys.md)）

これに加えて、モジュールを入れて機能を足せる。モジュールには無料のものと有料のものがあり、管理画面のマーケットプレイスから入れる（[「モジュールのマーケットプレイス: 機能を足す」](../modules/marketplace.md)）。
