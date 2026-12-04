# バックアップするディレクトリを暗号化する

外部のストレージやクラウドにバックアップを置くとき、ファイルが他人に見えない形にしておきたい。ディレクトリを `tar` でまとめ、パイプで `gpg` に渡せば、ファイル一つの暗号化済みバックアップになる。

```console
$ mkdir -p project/docs
$ echo 'ネットワーク構成' > project/docs/network.txt
$ echo 'パスワード一覧' > project/credentials.txt
$ tar czf - project | gpg --encrypt --recipient alice --output project.tar.gz.gpg
gpg: checking the trustdb
gpg: marginals needed: 3  completes needed: 1  trust model: pgp
gpg: depth: 0  valid:   1  signed:   1  trust: 0-, 0q, 0n, 0m, 0f, 1u
gpg: depth: 1  valid:   1  signed:   0  trust: 1-, 0q, 0n, 0m, 0f, 0u
gpg: next trustdb check due at 2029-12-03
$ ls -l project.tar.gz.gpg
-rw-rw-rw- 1 alice alice 418 Dec  4 12:47 project.tar.gz.gpg
```

`tar czf -` は、アーカイブを標準出力に書く。`gpg` は、標準入力から読んで、`--output` のファイルに暗号化して書く。平文のアーカイブはディスクに書かれない。

戻すときは、逆の向きにつなぐ。

```console
$ mkdir restore
$ gpg --decrypt project.tar.gz.gpg 2>/dev/null | tar xzf - -C restore
$ find restore -type f
restore/project/docs/network.txt
restore/project/credentials.txt
```

## `gpgtar`: GnuPG の付属コマンドを使う

GnuPG には、`tar` の代わりを務める `gpgtar` が付属している。暗号化の指定を、ひとつのコマンドで書ける。

```console
$ gpgtar --encrypt --recipient alice --output project.gpg project
$ rm -rf restore2; mkdir restore2
$ gpgtar --decrypt --directory restore2 project.gpg 2>&1 | tail -2
gpg: encrypted with cv25519 key, ID 902AFD0826DB49E3, created 2026-12-04
      "alice <alice@example.com>"
$ find restore2 -type f
restore2/project/docs/network.txt
restore2/project/credentials.txt
```

**自分用のバックアップでも、`--recipient` に自分を入れ忘れない。** 宛先にしなかった鍵では復号できない。パスフレーズだけで暗号化するなら、`gpgtar --symmetric` も使える。
