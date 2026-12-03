# Summary

- [はじめに](README.md)

## 第 1 部 イントロダクション

- [イントロダクション](intro/README.md)
  - [MikoPBX とはなにか](intro/what-is-mikopbx.md)
  - [動作環境](intro/requirements.md)
  - [MikoPBX の導入](intro/install.md)
- [基本的な使い方](basics/README.md)
  - [管理画面にログインする](basics/login.md)
  - [内線を作って通話する](basics/first-call.md)
  - [通話履歴で結果を確かめる](basics/check-cdr.md)

## 第 2 部 使い方

- [テレフォニー](telephony/README.md)
  - [従業員: 内線番号と転送を設定する](telephony/employees.md)
  - [通話キュー: 着信を複数人で受ける](telephony/call-queues.md)
  - [IVR メニュー: 音声案内で振り分ける](telephony/ivr-menu.md)
  - [カンファレンス: 会議室を作る](telephony/conference-rooms.md)
  - [サウンドファイル: 音声と保留音を登録する](telephony/sound-files.md)
  - [通話履歴: 記録と録音を調べる](telephony/cdr.md)
- [ルーティング](routing/README.md)
  - [テレフォニープロバイダー: 外線につなぐ](routing/providers.md)
  - [着信ルート: 外線からの着信を振り分ける](routing/incoming-routes.md)
  - [発信ルート: 外線への発信を振り分ける](routing/outbound-routes.md)
  - [非稼働時間: 夜間と休日の着信を切り替える](routing/off-work-times.md)
- [モジュール](modules/README.md)
  - [モジュールのマーケットプレイス: 機能を足す](modules/marketplace.md)
  - [ダイヤルプランアプリケーション: 番号に独自の処理を割り当てる](modules/dialplan-applications.md)
- [ネットワークとファイアウォール](network/README.md)
  - [ネットワークインターフェース: アドレスと NAT を設定する](network/interfaces.md)
  - [ファイアウォール: サブネットごとに通信を許可する](network/firewall.md)
  - [ハッキング保護: 総当たりの試行を遮断する](network/fail2ban.md)
- [システム](system/README.md)
  - [一般設定: PBX 全体の既定値を決める](system/general-settings.md)
  - [日時: タイムゾーンと時刻合わせ](system/time-settings.md)
  - [メールと通知: 不在着信を知らせる](system/mail-settings.md)
  - [AMI と ARI: 外部のプログラムから Asterisk を操作する](system/ami-ari.md)
  - [システムファイルのカスタマイズ: 生成される設定に手を加える](system/custom-files.md)
  - [API キー: REST API を呼び出す](system/api-keys.md)
- [運用](maintenance/README.md)
  - [更新: イメージを入れ替える](maintenance/update.md)
  - [システムログ: 原因を調べる](maintenance/system-logs.md)
  - [ストレージ: 録音の置き場所と保存期間](maintenance/storage.md)
  - [再起動と停止](maintenance/restart.md)
  - [バックアップ: 設定とデータを退避する](maintenance/backup.md)

## 第 3 部 レシピ

- [`curl` と `jq` で従業員をまとめて登録する](recipes/bulk-employees.md)
- [`asterisk -rx` で登録と通話の状態を調べる](recipes/asterisk-cli.md)
- [`sngrep` で SIP のやり取りを追う](recipes/sngrep.md)
- [管理画面のパスワードを忘れたとき](recipes/password-reset.md)
- [ポートを変えて起動する](recipes/ports.md)

## 付録

- [環境変数の一覧](appendix/env.md)
- [使うポートの一覧](appendix/ports.md)
- [ディレクトリの構成](appendix/directories.md)
