# Summary

- [はじめに](README.md)

## 第 1 部 イントロダクション

- [イントロダクション](intro/README.md)
  - [GnuPG とはなにか](intro/what-is-gnupg.md)
  - [動作環境](intro/requirements.md)
  - [GnuPG の導入](intro/install.md)
- [基本的な使い方](basics/README.md)
  - [`--quick-gen-key`: 自分の鍵を作る](basics/key.md)
  - [`--encrypt` / `--decrypt`: 暗号化して渡す](basics/encrypt.md)
  - [`--detach-sign` / `--verify`: 署名して改ざんを見つける](basics/sign.md)

## 第 2 部 使い方

- [鍵の管理](keys/README.md)
  - [`--quick-gen-key`: アルゴリズムと有効期限を指定して鍵を作る](keys/generate.md)
  - [`--list-keys` / `--list-secret-keys`: 鍵を一覧する](keys/list.md)
  - [`--quick-add-key`: 副鍵を足す](keys/subkey.md)
  - [`--quick-set-expire`: 有効期限を延ばす](keys/expire.md)
  - [`--quick-add-uid` / `--quick-revoke-uid`: ユーザー ID を足す・外す](keys/uid.md)
  - [`--gen-revoke`: 失効証明書を作る](keys/revoke.md)
- [鍵の交換と信頼](exchange/README.md)
  - [`--export` / `--import`: 公開鍵を渡す](exchange/export-import.md)
  - [フィンガープリントで鍵を確かめる](exchange/fingerprint.md)
  - [`--quick-sign-key`: 相手の鍵に署名する](exchange/sign-key.md)
  - [信頼のしくみ](exchange/trust.md)
  - [鍵サーバーと Web Key Directory](exchange/network.md)
- [暗号化と復号](encrypt/README.md)
  - [`--encrypt` / `--recipient`: 宛先を指定して暗号化する](encrypt/recipients.md)
  - [`--symmetric`: パスフレーズだけで暗号化する](encrypt/symmetric.md)
  - [`--decrypt`: 復号の出力を読む](encrypt/decrypt.md)
- [署名と検証](sign/README.md)
  - [`--sign` / `--clearsign` / `--detach-sign`: 署名の形を選ぶ](sign/sign.md)
  - [`--verify` と `gpgv`: 署名を検証する](sign/verify.md)
- [`gpg-agent` と pinentry](agent/README.md)
  - [パスフレーズが覚えられる時間](agent/cache.md)
  - [`pinentry-program`: パスフレーズの入力画面を選ぶ](agent/pinentry.md)
  - [`gpgconf` と `gpg-connect-agent`: デーモンを操作する](agent/gpgconf.md)
- [設定ファイルとホームディレクトリ](config/README.md)
  - [`gpg.conf`: オプションを既定にする](config/gpg-conf.md)
  - [`GNUPGHOME`: 鍵束を切り替える](config/gnupghome.md)
- [SSH とスマートカード](ssh/README.md)
  - [`enable-ssh-support`: `gpg-agent` を SSH エージェントにする](ssh/gpg-agent-ssh.md)
  - [スマートカードに鍵を置く](ssh/smartcard.md)

## 第 3 部 レシピ

- [レシピ](recipes/README.md)
  - [Git のコミットに署名する](recipes/git.md)
  - [バックアップするディレクトリを暗号化する](recipes/backup.md)
  - [配布物の署名を検証する](recipes/verify-download.md)
  - [鍵をバックアップして別のマシンへ移す](recipes/migrate.md)

## 付録

- [主なコマンドとオプションの一覧](appendix/options.md)
- [ファイルと環境変数の一覧](appendix/files.md)
