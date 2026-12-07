# 設定ファイルの一覧

設定ファイルは `/etc/asterisk` に置く。`make samples` で、サンプルが入る（[「ディレクトリとファイル: 設定と音声の置き場所」](../architecture/files.md)）。この付録は本書で使ったものを、用途ごとに並べた早見表である。24.0.0 では、`sip.conf` と `users.conf` は、存在しない（[「旧版からの移行」](migration.md)）。

## 全体と起動

| ファイル | 内容 |
|---|---|
| `asterisk.conf` | ディレクトリの位置、実行するユーザー、動作のオプション |
| `modules.conf` | 読み込むモジュールと、読み込まないモジュール（`noload`）（[「モジュール: 機能を足し引きする単位」](../architecture/modules.md)） |
| `logger.conf` | ログの出力先と種類（[「`logger.conf`: ログの出力先と種類」](../logging/logger.md)） |

## 電話機と外線

| ファイル | 内容 |
|---|---|
| `pjsip.conf` | 電話機、外線、`transport`、ACL（[「電話機をつなぐ」](../pjsip/README.md)[「外線との接続」](../trunks/README.md)） |
| `pjsip_wizard.conf` | `pjsip.conf` の複数のオブジェクトを、一つの定義から作る |
| `acl.conf` | 名前付きの ACL（[「攻撃を受ける入口を絞る」](../security/hardening.md)） |
| `rtp.conf` | RTP のポートの範囲、ICE、STUN、TURN |
| `codecs.conf` | コーデックの設定 |
| `indications.conf` | 発信音、話し中音などの、国ごとの音 |

## ダイヤルプランと機能

| ファイル | 内容 |
|---|---|
| `extensions.conf` | ダイヤルプラン（[「ダイヤルプランの基礎」](../dialplan/README.md)） |
| `features.conf` | 通話中の機能コード、パーキング（[「保留、パーキング、ページング、会議」](../features/README.md)） |
| `confbridge.conf` | 会議室のプロファイル |
| `musiconhold.conf` | 保留音のクラス |
| `voicemail.conf` | ボイスメールのメールボックス（[「ボイスメール」](../voicemail/README.md)） |
| `queues.conf` | キューとメンバー（[「キュー」](../queues/README.md)） |
| `say.conf` | 数、日時の読み上げの規則 |

## データベースと外部連携

| ファイル | 内容 |
|---|---|
| `res_odbc.conf` | ODBC の接続（[「データベース連携」](../database/README.md)） |
| `func_odbc.conf` | SQL をダイヤルプランの関数にする定義 |
| `extconfig.conf` | リアルタイム設定の表の対応 |
| `sorcery.conf` | PJSIP などのオブジェクトの、読み込み元の指定 |
| `manager.conf` | AMI（[「コールファイルと AMI」](../ami/README.md)） |
| `http.conf` | 内蔵の HTTP サーバー（HTTPS の待ち受けを含む） |
| `ari.conf` | ARI のユーザー（[「ARI」](../ari/README.md)） |

## 通話の記録

| ファイル | 内容 |
|---|---|
| `cdr.conf` | CDR の全体の設定（`unanswered`、`congestion` など）（[「CDR と CEL: 通話の記録」](../logging/cdr-cel.md)） |
| `cdr_custom.conf` | CDR の項目と順序を、自由に決める書き出し |
| `cdr_adaptive_odbc.conf` | CDR を、データベースの表の列に合わせて書く |
| `cel.conf`、`cel_custom.conf` | CEL の全体の設定と、書き出し先 |

ほかに、`iax.conf`（IAX2）、`agents.conf`、`amd.conf`（留守番電話の検出）など、本書で扱わなかった設定ファイルが、サンプルとして入る。

## 設定の変更を反映する

設定ファイルを書き換えたあと、反映のしかたは、ファイルによって違う。

| 変更したもの | 反映のしかた |
|---|---|
| `extensions.conf` | `dialplan reload` |
| `pjsip.conf`、`acl.conf` | `module reload res_pjsip.so`、`module reload acl` |
| `logger.conf` | `logger reload` |
| `manager.conf` | `module reload manager` |
| `extconfig.conf`、`sorcery.conf` | Asterisk の再起動が要る |
| `cel_custom.conf`、`cdr_custom.conf` | 設定が空のまま起動した場合は、`module load` が要る |
| `features.conf` | `core reload` |

迷ったら、`core reload` で、すべての設定を読み直せる。ただし、`extconfig.conf` と `sorcery.conf` は、`core reload` では反映されない。
