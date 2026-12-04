# 主なコマンドとオプションの一覧

本書で使ったコマンドとオプションを、用途ごとにまとめた。説明が詳しいページは、右の欄からたどれる。全体の一覧は `man gpg` か、GnuPG のドキュメントの `gpg` の章にある。

## 鍵を作る・管理する

| コマンド | 内容 | 詳細 |
|---|---|---|
| `--quick-gen-key`、`--quick-generate-key` | ユーザー ID、アルゴリズム、用途、有効期限を渡して鍵を作る | [「`--quick-gen-key`: アルゴリズムと有効期限を指定して鍵を作る」](../keys/generate.md) |
| `--full-gen-key`、`--full-generate-key` | 対話で鍵を作る | 同上 |
| `--quick-add-key` | 副鍵を足す | [「`--quick-add-key`: 副鍵を足す」](../keys/subkey.md) |
| `--quick-set-expire` | 有効期限を変える | [「`--quick-set-expire`: 有効期限を延ばす」](../keys/expire.md) |
| `--quick-add-uid`、`--quick-revoke-uid` | ユーザー ID を足す、取り消す | [「`--quick-add-uid` / `--quick-revoke-uid`: ユーザー ID を足す・外す」](../keys/uid.md) |
| `--gen-revoke` | 失効証明書を作る | [「`--gen-revoke`: 失効証明書を作る」](../keys/revoke.md) |
| `--list-keys`、`-k` | 公開鍵を一覧する | [「`--list-keys` / `--list-secret-keys`: 鍵を一覧する」](../keys/list.md) |
| `--list-secret-keys`、`-K` | 秘密鍵を一覧する | 同上 |
| `--list-sigs` | 署名も含めて一覧する | 同上 |
| `--fingerprint` | フィンガープリントを表示する | [「フィンガープリントで鍵を確かめる」](../exchange/fingerprint.md) |
| `--delete-keys` | 公開鍵を鍵束から削除する | [「`--quick-sign-key`: 相手の鍵に署名する」](../exchange/sign-key.md) |

## 鍵を渡す・信頼する

| コマンド | 内容 | 詳細 |
|---|---|---|
| `--export` | 公開鍵を出力する | [「`--export` / `--import`: 公開鍵を渡す」](../exchange/export-import.md) |
| `--export-secret-keys` | 秘密鍵を出力する | 同上 |
| `--export-secret-subkeys` | 副鍵の秘密鍵だけを出力する | [「鍵をバックアップして別のマシンへ移す」](../recipes/migrate.md) |
| `--import` | 鍵を取り込む | [「`--export` / `--import`: 公開鍵を渡す」](../exchange/export-import.md) |
| `--show-keys` | ファイルの鍵を、取り込まずに一覧する | 同上 |
| `--quick-sign-key`、`--quick-lsign-key` | 相手の鍵に署名する、ローカル署名を付ける | [「`--quick-sign-key`: 相手の鍵に署名する」](../exchange/sign-key.md) |
| `--edit-key` | 鍵の対話的な編集（`trust` など） | [「信頼のしくみ」](../exchange/trust.md) |
| `--export-ownertrust`、`--import-ownertrust` | 所有者の信頼を書き出す、取り込む | 同上 |
| `--check-trustdb` | 信頼データベースを再計算する | 同上 |
| `--send-keys`、`--recv-keys`、`--search-keys`、`--refresh-keys` | 鍵サーバーとやりとりする | [「鍵サーバーと Web Key Directory」](../exchange/network.md) |
| `--locate-keys` | メールアドレスから鍵を探す | 同上 |

## 暗号化・署名・検証

| コマンドとオプション | 内容 | 詳細 |
|---|---|---|
| `--encrypt`、`-e` | 暗号化する | [「`--encrypt` / `--recipient`: 宛先を指定して暗号化する」](../encrypt/recipients.md) |
| `--recipient`、`-r` | 宛先を指定する | 同上 |
| `--encrypt-to` | 常に宛先に加える鍵を指定する | 同上 |
| `--hidden-recipient`、`-R` | 宛先のキー ID を隠す | 同上 |
| `--symmetric`、`-c` | パスフレーズだけで暗号化する | [「`--symmetric`: パスフレーズだけで暗号化する」](../encrypt/symmetric.md) |
| `--decrypt`、`-d` | 復号する。署名つきなら、検証もする | [「`--decrypt`: 復号の出力を読む」](../encrypt/decrypt.md) |
| `--sign`、`-s` | 本文に署名を埋め込む | [「`--sign` / `--clearsign` / `--detach-sign`: 署名の形を選ぶ」](../sign/sign.md) |
| `--clearsign` | 読める形のまま署名する | 同上 |
| `--detach-sign`、`-b` | 署名を別ファイルにする | 同上 |
| `--local-user`、`-u` | 署名に使う鍵を選ぶ | 同上 |
| `--verify` | 署名を検証する | [「`--verify` と `gpgv`: 署名を検証する」](../sign/verify.md) |
| `--status-fd` | 結果を、機械が読む形で出す | 同上 |
| `--armor`、`-a` | 出力をテキスト形式にする | [「`--encrypt` / `--decrypt`: 暗号化して渡す」](../basics/encrypt.md) |
| `--output`、`-o` | 出力先のファイルを指定する | 同上 |
| `--list-packets` | 暗号化や署名のパケットを表示する | [「`--decrypt`: 復号の出力を読む」](../encrypt/decrypt.md) |

## 実行の制御

| オプション | 内容 | 詳細 |
|---|---|---|
| `--batch` | 質問をせず、尋ねるはずの場面では失敗する | [「`--gen-revoke`: 失効証明書を作る」](../keys/revoke.md) |
| `--yes` | 確認の質問に、すべて「はい」と答える | [「`--encrypt` / `--recipient`: 宛先を指定して暗号化する」](../encrypt/recipients.md) |
| `--pinentry-mode loopback` | pinentry を使わず、パスフレーズを `gpg` に渡す | [「`pinentry-program`: パスフレーズの入力画面を選ぶ」](../agent/pinentry.md) |
| `--passphrase`、`--passphrase-file`、`--passphrase-fd` | パスフレーズを渡す | 同上 |
| `--homedir` | ホームディレクトリを指定する | [「`GNUPGHOME`: 鍵束を切り替える」](../config/gnupghome.md) |
| `--trust-model always` | 鍵の有効性の判定を省く | [「信頼のしくみ」](../exchange/trust.md) |
| `--faked-system-time` | 時刻を偽って実行する | [「`--quick-set-expire`: 有効期限を延ばす」](../keys/expire.md) |
