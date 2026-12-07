# ディストリビューションのパッケージ

`apt install asterisk` や `dnf install asterisk` で済むなら、ビルドの手間は要らない。そう期待して、Debian、Ubuntu、Fedora のパッケージのバージョンを調べた。

## 配布されているバージョンを調べる

```console
$ apt-cache policy asterisk
asterisk:
  Installed: (none)
  Candidate: (none)
  Version table:
$ apt-cache policy asterisk | head -n 6
asterisk:
  Installed: (none)
  Candidate: 1:20.6.0~dfsg+~cs6.13.40431414-2build5
  Version table:
     1:20.6.0~dfsg+~cs6.13.40431414-2build5 500
        500 http://archive.ubuntu.com/ubuntu noble/universe amd64 Packages
$ dnf -q list --available asterisk
Available packages
asterisk.i686   18.26.4-3.fc44 updates
asterisk.x86_64 18.26.4-3.fc44 updates
```

調べた時点（2026 年 12 月 7 日）の結果は次のとおりである。

| ディストリビューション | `asterisk` パッケージ |
|---|---|
| Debian 13（trixie） | 無い（`Candidate: (none)`） |
| Ubuntu 24.04 | 20.6.0（`universe`） |
| Fedora 44 | 18.26.4 |

どれも、本書が対象にする 24.0.0 ではない。Debian 13 は `asterisk` 本体のパッケージを配布していない（`asterisk-core-sounds-en` のような音声のパッケージは配布している）。上流のプロジェクトは 18 系のサポートを 2025 年 10 月 20 日に終えている（EOL）。20 系も 2026 年 10 月 19 日からセキュリティ修正だけを行う期間に入っている（出典: 公式ドキュメントの Asterisk Versions）。公式ドキュメントも、パッケージを配る公式のリポジトリは存在せず、ディストリビューションが保守するパッケージは古いことがあると書いている。

## パッケージを使うか

電話機を数台つなぐだけの試験なら、古いバージョンでも動く。ただし、電話の PBX はインターネットから攻撃を受けやすく、セキュリティ修正を受け取れるかどうかが運用の安全に直結する。常用する PBX はサポート期間内のバージョンを、ソースからビルドして入れる（[「ソースからビルドする」](build.md)）。

パッケージで入れた Asterisk を使う場合も、設定ファイルの書き方は本書と同じである。ただし、ビルドで有効にしたモジュールと、ファイルの置き場所は、配布元が決める。手元の Asterisk のバージョンは `asterisk -V` で、置き場所は `core show settings` や `asterisk.conf` で確かめる。
