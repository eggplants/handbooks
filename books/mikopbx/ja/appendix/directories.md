# ディレクトリの構成

問題を調べるときやバックアップを取るときに、どこに何があるかを知っていると迷わない。コンテナの中の主な場所を、残るものと、作り直されるものに分けて挙げる。

## ボリュームに置かれ、残るもの

```text
/cf
├── conf
│   └── mikopbx.db                設定のデータベース
└── private

/storage/usbdisk1/mikopbx
├── astlogs/asterisk              通話履歴のデータベース（cdr.db）
├── astspool
│   ├── monitor                   通話の録音。年/月/日/時のディレクトリに分かれる
│   └── voicemail                 ボイスメール
├── media
│   ├── custom                    登録した音声ファイル
│   ├── moh                       保留音
│   └── avatars                   従業員の画像
├── custom_modules                入れたモジュール
├── log                           ログ
│   ├── asterisk                  messages、verbose、security_log
│   ├── system                    messages
│   ├── nginx                     access.log、error.log
│   └── fail2ban                  fail2ban.log
├── fail2ban                      ブロックの記録
├── backup
├── persistence
└── tmp                           一時ファイル
```

`/storage` の下に `usbdisk1` という名前が入っているのは、実機で録音用のディスクを接続する作りの名残である。Docker でも同じ場所が使われる。

## イメージに含まれ、コンテナを作り直すと元に戻るもの

| 場所 | 内容 |
|---|---|
| `/etc/asterisk/` | Asterisk の設定ファイル。起動のときと、設定を保存したときに生成される |
| `/usr/www/` | MikoPBX 本体のプログラム |
| `/offload/asterisk/sounds/` | システムの音声。言語ごとのディレクトリ（`en-en`、`ja-jp` など）に分かれる |
| `/etc/rc/console_menu` | コンソールメニュー |
| `/etc/version` | MikoPBX のバージョン |

これらを直接書き換えても、コンテナを作り直すと失われる。`/etc/asterisk/` のファイルは設定を保存しただけでも生成し直される。残したい変更は管理画面の「システムファイルのカスタマイズ」で行う（[「システムファイルのカスタマイズ: 生成される設定に手を加える」](../system/custom-files.md)）。

## データベースを直接見る

設定のデータベースは SQLite で、コンテナの中の `sqlite3` で読める。管理画面や API で見えない値を確かめたいときに使う。

```console
$ docker exec mikopbx sqlite3 /cf/conf/mikopbx.db \
    "select key, value from m_PbxSettings where key in ('Name', 'PBXTimezone', 'WebAdminLanguage', 'SSHPort')"
Name|acme-pbx
PBXTimezone|Asia/Tokyo
SSHPort|2222
WebAdminLanguage|ja
```

**データベースを直接書き換えることは勧めない。** MikoPBX は画面や API からの保存をきっかけに設定ファイルを生成し直す。データベースだけを書き換えると、設定ファイルとの食い違いが残る。変更は管理画面か REST API で行う。
