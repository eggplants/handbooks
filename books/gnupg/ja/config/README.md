# 設定ファイルとホームディレクトリ

`gpg` の設定はホームディレクトリの中の、プログラムごとの設定ファイルに分かれて置かれる。どの設定をどのファイルに書くかが分かれば、設定が効かないときの原因を探しやすい。

![ホームディレクトリ ~/.gnupg の下に、gpg.conf、gpg-agent.conf、dirmngr.conf、common.conf、private-keys-v1.d、public-keys.d、trustdb.gpg が並ぶ図](../images/homedir.svg)

既定のホームディレクトリは `~/.gnupg` で、`GNUPGHOME` で変えられる。設定ファイルは対応するプログラムの名前を付けて `gpg.conf`、`gpg-agent.conf`、`dirmngr.conf` のように置く。複数のプログラムに共通する設定は `common.conf` に書く。設定ファイルは `gpg` の長いオプションから先頭の `--` を除いた形で一行に一つ書く。
