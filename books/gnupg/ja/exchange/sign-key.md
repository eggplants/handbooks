# `--quick-sign-key`: 相手の鍵に署名する

取り込んだボブの鍵で暗号化しようとすると、`gpg` は、この鍵が本当にボブのものかどうか分からないと言って止まる。

```console
$ echo hello > hello.txt
$ gpg --encrypt --recipient bob@example.com hello.txt
gpg: checking the trustdb
gpg: marginals needed: 3  completes needed: 1  trust model: pgp
gpg: depth: 0  valid:   1  signed:   0  trust: 0-, 0q, 0n, 0m, 0f, 1u
gpg: next trustdb check due at 2029-12-03
gpg: 4358F372415FEC25: There is no assurance this key belongs to the named user
gpg: cannot open '/dev/tty': No such device or address
```

`There is no assurance this key belongs to the named user` は、「この鍵が名乗った人のものだという保証がない」という警告である。端末では続けるかどうかを尋ねる画面になる。このときは、フィンガープリントを照合してから署名すれば、警告が出なくなる。

鍵への署名は「この鍵とユーザー ID の組が、確かに本人のものだと、自分が確かめた」という、自分の鍵による宣言である。`--quick-sign-key` に、署名する鍵のフィンガープリントを渡す。

```console
$ gpg --quick-sign-key 0774F30D5E03358C58E3EB6D25FF3E7E3D0954E6

pub  ed25519/25FF3E7E3D0954E6
     created: 2026-12-04  expires: 2029-12-03  usage: SC  
     trust: unknown       validity: unknown
      0774F30D5E03358C58E3EB6D25FF3E7E3D0954E6

     bob <bob@example.com>

This key is due to expire on 2029-12-03.
$ gpg -k bob
gpg: checking the trustdb
gpg: marginals needed: 3  completes needed: 1  trust model: pgp
gpg: depth: 0  valid:   1  signed:   1  trust: 0-, 0q, 0n, 0m, 0f, 1u
gpg: depth: 1  valid:   1  signed:   0  trust: 1-, 0q, 0n, 0m, 0f, 0u
gpg: next trustdb check due at 2029-12-03
pub   ed25519 2026-12-04 [SC] [expires: 2029-12-03]
      0774F30D5E03358C58E3EB6D25FF3E7E3D0954E6
uid           [  full  ] bob <bob@example.com>
sub   cv25519 2026-12-04 [E]
      00535C4E7241D3B6CD24363A4358F372415FEC25
$ gpg --encrypt --recipient bob@example.com hello.txt
```

署名したあと、ボブのユーザー ID は `full` になり、暗号化できた。署名は `--list-sigs` で見える。

```console
$ gpg --list-sigs bob
pub   ed25519 2026-12-04 [SC] [expires: 2029-12-03]
      0774F30D5E03358C58E3EB6D25FF3E7E3D0954E6
uid           [  full  ] bob <bob@example.com>
sig 3    N   25FF3E7E3D0954E6 2026-12-04  [self-signature]
sig          24588DEDE66E3739 2026-12-04  alice <alice@example.com>
sub   cv25519 2026-12-04 [E]
      00535C4E7241D3B6CD24363A4358F372415FEC25
sig      N   25FF3E7E3D0954E6 2026-12-04  [self-signature]
```

自分（`24588DEDE66E3739`）の署名が、ボブのユーザー ID に付いた。

**署名はその鍵の一部になり、鍵を渡すと一緒に相手に渡る。** 署名した鍵を鍵サーバーへ送ると、アリスがボブの鍵を確かめたという事実が、世界中に見える。それが望ましくないときは、`--quick-lsign-key` でローカル署名にする。ローカル署名は自分の鍵束の中でだけ有効で、エクスポートしても出力されない。

```console
$ gpg --batch --yes --delete-keys bob
$ gpg --import bob.pub.asc
gpg: key 25FF3E7E3D0954E6: public key "bob <bob@example.com>" imported
gpg: Total number processed: 1
gpg:               imported: 1
gpg: marginals needed: 3  completes needed: 1  trust model: pgp
gpg: depth: 0  valid:   1  signed:   0  trust: 0-, 0q, 0n, 0m, 0f, 1u
gpg: next trustdb check due at 2029-12-03
$ gpg --quick-lsign-key 0774F30D5E03358C58E3EB6D25FF3E7E3D0954E6

pub  ed25519/25FF3E7E3D0954E6
     created: 2026-12-04  expires: 2029-12-03  usage: SC  
     trust: unknown       validity: unknown
      0774F30D5E03358C58E3EB6D25FF3E7E3D0954E6

     bob <bob@example.com>

This key is due to expire on 2029-12-03.

The signature will be marked as non-exportable.
$ gpg --list-sigs bob
gpg: checking the trustdb
gpg: marginals needed: 3  completes needed: 1  trust model: pgp
gpg: depth: 0  valid:   1  signed:   1  trust: 0-, 0q, 0n, 0m, 0f, 1u
gpg: depth: 1  valid:   1  signed:   0  trust: 1-, 0q, 0n, 0m, 0f, 0u
gpg: next trustdb check due at 2029-12-03
pub   ed25519 2026-12-04 [SC] [expires: 2029-12-03]
      0774F30D5E03358C58E3EB6D25FF3E7E3D0954E6
uid           [  full  ] bob <bob@example.com>
sig 3    N   25FF3E7E3D0954E6 2026-12-04  [self-signature]
sig   L      24588DEDE66E3739 2026-12-04  alice <alice@example.com>
sub   cv25519 2026-12-04 [E]
      00535C4E7241D3B6CD24363A4358F372415FEC25
sig      N   25FF3E7E3D0954E6 2026-12-04  [self-signature]
$ gpg --export bob | gpg --show-keys --with-sig-list
pub   ed25519 2026-12-04 [SC] [expires: 2029-12-03]
      0774F30D5E03358C58E3EB6D25FF3E7E3D0954E6
uid                      bob <bob@example.com>
sig 3    N   25FF3E7E3D0954E6 2026-12-04  [self-signature]
sub   cv25519 2026-12-04 [E]
      00535C4E7241D3B6CD24363A4358F372415FEC25
sig      N   25FF3E7E3D0954E6 2026-12-04  [self-signature]
```

署名の行は `sig L` となり、ローカル署名であることが分かる。最後の行で、エクスポートした鍵のパケットに、アリスの署名は含まれていない。
