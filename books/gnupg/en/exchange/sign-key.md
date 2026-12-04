# `--quick-sign-key`: sign someone's key

If you try to encrypt with Bob's imported key, `gpg` stops and says that it cannot tell whether the key really belongs to Bob.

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

`There is no assurance this key belongs to the named user` is a warning that nothing guarantees that the key belongs to the person it names. In a terminal, you get a prompt asking whether to go ahead. In this situation, if you compare the fingerprints and then sign the key, the warning no longer appears.

Signing a key is a declaration, made with your own key, that you have checked that this pair of key and user ID really belongs to the person. Pass `--quick-sign-key` the fingerprint of the key to sign.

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

After the signing, Bob's user ID became `full`, and the encryption worked. You can see the signature with `--list-sigs`.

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

Your signature (`24588DEDE66E3739`) is now on Bob's user ID.

**The signature becomes part of that key, and it goes to the other person along with the key when you hand the key over.** If you send the signed key to a keyserver, the fact that Alice checked Bob's key becomes visible to the whole world. If that is not what you want, make it a local signature with `--quick-lsign-key`. A local signature is valid only inside your own keyring, and it is not output even when you export the key.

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

The signature line now reads `sig L`, which shows that it is a local signature. In the last command, the packets of the exported key do not contain Alice's signature.
