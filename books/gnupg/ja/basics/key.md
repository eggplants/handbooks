# `--quick-gen-key`: 自分の鍵を作る

最初にやることは、自分の鍵を作ることである。ユーザー ID に名前とメールアドレスを渡す。

```console
$ gpg --quick-gen-key 'alice <alice@example.com>'
```

ターミナルでこのまま実行すると、パスフレーズを入力する画面が開く。パスフレーズは、秘密鍵のファイルが盗まれたときに、そのまま使われてしまわないための合言葉である。忘れると秘密鍵が使えなくなり、取り戻す方法はない。

以下の実行例には画面を開かずに鍵を作る形を使う。パスフレーズを空にしているので、実験のとき以外は真似をしないでほしい。

```console
$ gpg --batch --pinentry-mode loopback --passphrase '' --quick-gen-key 'alice <alice@example.com>'
gpg: directory '/home/alice/.gnupg' created
gpg: /home/alice/.gnupg/trustdb.gpg: trustdb created
gpg: directory '/home/alice/.gnupg/openpgp-revocs.d' created
gpg: revocation certificate stored as '/home/alice/.gnupg/openpgp-revocs.d/76DFA879F55A0530A83E98F728D51719E6AB20D3.rev'
```

`--pinentry-mode loopback` は、パスフレーズを画面に尋ねずに、`--passphrase` で渡した値を使う指定である。実行すると、ホームディレクトリに `~/.gnupg` ができ、その中にトラストデータベース（`trustdb.gpg`）と、失効証明書（`openpgp-revocs.d/` の下の `.rev` ファイル）が作られる。失効証明書は鍵を使えなくするための書類で、[「`--gen-revoke`: 失効証明書を作る」](../keys/revoke.md)で説明する。

できた鍵は `--list-secret-keys`（短くは `-K`）で見られる。

```console
$ gpg -K
gpg: checking the trustdb
gpg: marginals needed: 3  completes needed: 1  trust model: pgp
gpg: depth: 0  valid:   1  signed:   0  trust: 0-, 0q, 0n, 0m, 0f, 1u
gpg: next trustdb check due at 2029-12-03
[keyboxd]
---------
sec   ed25519 2026-12-04 [SC] [expires: 2029-12-03]
      76DFA879F55A0530A83E98F728D51719E6AB20D3
uid           [ultimate] alice <alice@example.com>
ssb   cv25519 2026-12-04 [E]
      C9A541A10FE1A7ED50A2C8525C4B6A6F6F68F0AB
```

`sec` の行は秘密鍵のある主鍵、`ssb` の行はその副鍵である。`ed25519` と `cv25519` は鍵のアルゴリズムで、`--quick-gen-key` にユーザー ID だけを渡すと、署名（S）と他の鍵への証明（C）を担う Ed25519 の主鍵と、暗号化（E）を担う Curve25519 の副鍵が作られる。`expires` は鍵の有効期限で、指定しないと 3 年後になる。長い 40 桁の 16 進数は鍵のフィンガープリントで、その鍵を一意に指す。

鍵の作り方を細かく指定する方法は、[「`--quick-gen-key`: アルゴリズムと有効期限を指定して鍵を作る」](../keys/generate.md)で説明する。
