# `--export` / `--import`: 公開鍵を渡す

ボブから「公開鍵を送るので暗号化して返してほしい」と言われたとする。ボブは自分の公開鍵をファイルに書き出し、アリスはそのファイルを取り込む。

ボブの側では、`--export` で公開鍵を出力する。出力はバイナリなので、メールに添付するなら `--armor`（`-a`）を付けてテキストにする。

```console
$ export GNUPGHOME=$HOME/bobhome
$ gpg --armor --export bob@example.com > bob.pub.asc
$ head -4 bob.pub.asc
-----BEGIN PGP PUBLIC KEY BLOCK-----

mDMEaxKwRRYJKwYBBAHaRw8BAQdAa6steTGkMtxCaCbGYtCnmpCTsbLhCT01S6y5
Q6T99Ky0FWJvYiA8Ym9iQGV4YW1wbGUuY29tPoi1BBMWCgBdFiEEB3TzDV4DNYxY
```

`--export` は、秘密鍵を出力しない。公開鍵なので、メールで送っても、Web に載せてもよい。

アリスの側では、受け取ったファイルを取り込む前に、中身を確かめておく。`--show-keys` は、取り込まずに、ファイルの内容を一覧する。

```console
$ export GNUPGHOME=$HOME/.gnupg
$ gpg --show-keys bob.pub.asc
pub   ed25519 2026-12-04 [SC] [expires: 2029-12-03]
      0774F30D5E03358C58E3EB6D25FF3E7E3D0954E6
uid                      bob <bob@example.com>
sub   cv25519 2026-12-04 [E]
      00535C4E7241D3B6CD24363A4358F372415FEC25
```

意図した鍵であることが確かめられたら、`--import` で取り込む。

```console
$ gpg --import bob.pub.asc
gpg: key 25FF3E7E3D0954E6: public key "bob <bob@example.com>" imported
gpg: Total number processed: 1
gpg:               imported: 1
$ gpg -k bob
gpg: checking the trustdb
gpg: marginals needed: 3  completes needed: 1  trust model: pgp
gpg: depth: 0  valid:   1  signed:   0  trust: 0-, 0q, 0n, 0m, 0f, 1u
gpg: next trustdb check due at 2029-12-03
pub   ed25519 2026-12-04 [SC] [expires: 2029-12-03]
      0774F30D5E03358C58E3EB6D25FF3E7E3D0954E6
uid           [ unknown] bob <bob@example.com>
sub   cv25519 2026-12-04 [E]
      00535C4E7241D3B6CD24363A4358F372415FEC25
```

取り込んだ直後の鍵は、有効性が `unknown` である。この状態では暗号化の宛先にしようとしても、`gpg` が確認を求める。確認の求め方と、解消のしかたは[「`--quick-sign-key`: 相手の鍵に署名する」](sign-key.md)で説明する。同じファイルを二度取り込んでも、鍵が重複するわけではない。

```console
$ gpg --import bob.pub.asc
gpg: key 25FF3E7E3D0954E6: "bob <bob@example.com>" not changed
gpg: Total number processed: 1
gpg:              unchanged: 1
```

`unchanged: 1` と出て、鍵束は変わらない。新しい副鍵やユーザー ID、署名が付いた鍵なら、その差分が取り込まれる。有効期限を延ばした公開鍵を、相手に配り直す操作も同じ `--import` で受け取ってもらえる。

## 秘密鍵を出力する

`--export-secret-keys` は、秘密鍵を出力する。別のマシンへ鍵を移すときや、バックアップを取るときに使う。

```console
$ gpg --export-secret-keys --armor alice@example.com > alice.sec.asc
```

出力されるのは、パスフレーズで保護された秘密鍵である。ただし、パスフレーズが空の鍵なら、ファイルを手に入れた人がそのまま使える。**このファイルは公開鍵のようにメールに添付したり、クラウドにそのまま置いたりしない。** 鍵のバックアップの取り方は[「鍵をバックアップして別のマシンへ移す」](../recipes/migrate.md)で説明する。
