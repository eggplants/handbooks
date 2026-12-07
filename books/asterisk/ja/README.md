# はじめに

事務所の机に電話機が並んでいる。隣の席の内線を呼ぶには、番号を押す。外に出るときは、頭に 0 を付ける。席を外している人あての電話は、留守番電話に入る。この動きを、箱の中の設定ファイルを書き換えて、自分で決めたい。

Asterisk はそのための道具である。電話機と外線のあいだに入って、どの電話を、どこへ、どうつなぐかを、設定ファイルに書いたとおりに実行する、オープンソースの PBX である。本書は、Asterisk を動かしながら、電話機をつなぎ、ダイヤルプランを書き、留守番電話やキューを作り、データベースや外のプログラムと連携させ、運用で気をつけることまでを、順に説明する。

## 対象読者

Linux のコマンドラインで、設定ファイルを編集してサービスを動かせる人を想定している。電話や SIP の知識はいらない。必要な用語は出てきたところで説明する。

## 対象バージョン

本書の説明と実行例は Asterisk 24.0.0（2026 年 11 月 5 日リリース）にもとづく。24 は LTS（長期サポート）の系列である。手元のバージョンは `asterisk -V` で確かめられる。

## 実行例の環境

すべての実行例は Docker のコンテナで動かして得た。

| 役 | 内容 |
|---|---|
| PBX | Debian 13（trixie）に、ソースから 24.0.0 をビルドして入れたコンテナ `pbx`。`make samples` で、サンプルの設定ファイルを置いた |
| 外線の事業者 | もう一台の Asterisk（`itsp`）。事業者の役を、代わりに務める |
| 電話機 | ソフトフォンの baresip を、コンテナ 3 台で動かした（`alice`、`bob`、`carol`）。電話の呼び出し、応答、ボタンの入力を、コマンドで操作できる |

実機の IP 電話機と、実際の外線は、使っていない。そのため、実際の電話機で起きる細かい違い（機種ごとの癖）や、事業者の実際の動作は、確かめていない。確かめていない部分には各ページで「動かして確かめていない」と書いた。

## 表記

コマンドの入力行は `$` で始めて、出力と区別する。例のユーザー名は `alice`、`bob`、`carol` である。架空の会社は `acme`、ホストは `example.com` とした。

```console
$ asterisk -rx 'core show uptime'
System uptime: 22 seconds
Last reload: 22 seconds
```

`asterisk -rx '...'` は、Asterisk の CLI のコマンドを、シェルから一つ実行する。対話の画面に入る `asterisk -r` でも、同じコマンドが使える。

## 読み方

はじめて Asterisk を触るなら、第 1 部から順に読むと、電話機が鳴るところまで、一本の道で進める。

- 第 1 部（[「イントロダクション」](intro/README.md)、[「アーキテクチャ」](architecture/README.md)、[「Asterisk の導入」](install/README.md)）は、Asterisk の素性と、仕組み、ソースからのビルドと起動を述べる。
- 第 2 部（[「証明書と暗号化」](secure/README.md)、[「電話機をつなぐ」](pjsip/README.md)、[「ダイヤルプランの基礎」](dialplan/README.md)、[「外線との接続」](trunks/README.md)）が、電話機をつないで、内線と外線の通話ができるまでである。
- 第 3 部は PBX の機能を一つずつ作る。[「ボイスメール」](voicemail/README.md)、[「言語と地域の設定」](i18n/README.md)、[「ダイヤルプランを深く」](dialplan-advanced/README.md)、[「保留、パーキング、ページング、会議」](features/README.md)、[「キュー」](queues/README.md)、[「デバイスの状態」](device-states/README.md)、[「自動応答」](auto-attendant/README.md)がある。
- 第 4 部は外のシステムとの連携である。[「データベース連携」](database/README.md)、[「IVR 入門」](ivr/README.md)、[「コールファイルと AMI」](ami/README.md)、[「AGI」](agi/README.md)、[「ARI」](ari/README.md)、[「WebRTC」](webrtc/README.md)を扱う。
- 第 5 部は運用で、[「ログと通話記録」](logging/README.md)と[「セキュリティ」](security/README.md)を扱う。
- 付録に、[「旧版からの移行」](appendix/migration.md)、[「設定ファイルの一覧」](appendix/config-files.md)、[「CLI コマンドの早見表」](appendix/cli.md)を置いた。

すでに動かしている PBX のある人は、必要な章から読める。ネットで見つけた設定例が動かないときは、付録の[「旧版からの移行」](appendix/migration.md)が手がかりになる。外に公開する PBX を預かるなら、第 2 部のあとで、[「セキュリティ」](security/README.md)の章を読んでおく。
