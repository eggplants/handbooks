# ファイルと環境変数の一覧

## ホームディレクトリのファイル

ホームディレクトリ（既定は `~/.gnupg`）に作られるファイルと、その役割である。`gpgconf --list-dirs homedir` で、実際の場所を確かめられる。

| ファイル | 役割 |
|---|---|
| `gpg.conf` | `gpg` の設定。[「`gpg.conf`: オプションを既定にする」](../config/gpg-conf.md) |
| `gpg-agent.conf` | `gpg-agent` の設定。[「パスフレーズが覚えられる時間」](../agent/cache.md) |
| `dirmngr.conf` | `dirmngr` の設定。鍵サーバーの指定など。[「鍵サーバーと Web Key Directory」](../exchange/network.md) |
| `common.conf` | 複数のプログラムに共通する設定。`use-keyboxd` など |
| `public-keys.d/` | `keyboxd` が公開鍵を保存するデータベース |
| `pubring.kbx` | `keyboxd` を使わないときの、公開鍵の鍵束 |
| `private-keys-v1.d/` | `gpg-agent` が秘密鍵を保存するディレクトリ。鍵ごとに、キーグリップを名前にしたファイルになる |
| `trustdb.gpg` | 信頼データベース。所有者の信頼を保存する |
| `openpgp-revocs.d/` | 鍵を作ったときに自動で作られる、失効証明書。[「`--gen-revoke`: 失効証明書を作る」](../keys/revoke.md) |
| `sshcontrol` | SSH の鍵として扱う鍵のキーグリップの一覧。非推奨で、`Use-for-ssh` 属性に置き換わった。[「`enable-ssh-support`: `gpg-agent` を SSH エージェントにする」](../ssh/gpg-agent-ssh.md) |
| `S.gpg-agent` ほか `S.*` | デーモンとの通信に使うソケット |

## 環境変数

| 環境変数 | 内容 |
|---|---|
| `GNUPGHOME` | ホームディレクトリ。[「`GNUPGHOME`: 鍵束を切り替える」](../config/gnupghome.md) |
| `GPG_TTY` | パスフレーズを尋ねる端末。`$(tty)` の値にする。[「`pinentry-program`: パスフレーズの入力画面を選ぶ」](../agent/pinentry.md) |
| `SSH_AUTH_SOCK` | `ssh` が署名を頼む socket。`gpg-agent` の SSH 用 socket を指す。[「`enable-ssh-support`: `gpg-agent` を SSH エージェントにする」](../ssh/gpg-agent-ssh.md) |

## `gpg-agent.conf` の主な設定

| 設定 | 設定しないとき | 内容 |
|---|---|---|
| `default-cache-ttl` | 600 | パスフレーズを覚えておく時間（秒）。使うたびに延びる |
| `max-cache-ttl` | 7200 | パスフレーズを覚えておく最大の時間（秒） |
| `default-cache-ttl-ssh` | 1800 | SSH の鍵に対する `default-cache-ttl` |
| `max-cache-ttl-ssh` | 7200 | SSH の鍵に対する `max-cache-ttl` |
| `pinentry-program` | `pinentry` | パスフレーズの入力画面のプログラム |
| `enable-ssh-support` | なし | `gpg-agent` を SSH エージェントとして使う |
