# `--list-keys` / `--list-secret-keys`: list keys

As your keyring grows, you more often need to check which keys are yours, which ones you received from other people, and when each one expires.

`--list-keys` (`-k`) lists the public keys in your keyring. `--list-secret-keys` (`-K`) shows only the keys for which you have the secret key. If you pass part of a user ID as an argument, the list narrows to the keys that match.

```console
$ gpg -k
gpg: checking the trustdb
gpg: marginals needed: 3  completes needed: 1  trust model: pgp
gpg: depth: 0  valid:   1  signed:   1  trust: 0-, 0q, 0n, 0m, 0f, 1u
gpg: depth: 1  valid:   1  signed:   0  trust: 1-, 0q, 0n, 0m, 0f, 0u
gpg: next trustdb check due at 2029-12-03
[keyboxd]
---------
pub   ed25519 2026-12-04 [SC] [expires: 2029-12-03]
      0774F30D5E03358C58E3EB6D25FF3E7E3D0954E6
uid           [  full  ] bob <bob@example.com>
sub   cv25519 2026-12-04 [E]
      00535C4E7241D3B6CD24363A4358F372415FEC25

pub   ed25519 2026-12-04 [SC] [expires: 2029-12-03]
      2FD338D8F81B116C9016F77A24588DEDE66E3739
uid           [ultimate] alice <alice@example.com>
sub   cv25519 2026-12-04 [E]
      31D595BE1F528ACA2807F3F1902AFD0826DB49E3
$ gpg -K
[keyboxd]
---------
sec   ed25519 2026-12-04 [SC] [expires: 2029-12-03]
      2FD338D8F81B116C9016F77A24588DEDE66E3739
uid           [ultimate] alice <alice@example.com>
ssb   cv25519 2026-12-04 [E]
      31D595BE1F528ACA2807F3F1902AFD0826DB49E3
$ gpg -k bob
pub   ed25519 2026-12-04 [SC] [expires: 2029-12-03]
      0774F30D5E03358C58E3EB6D25FF3E7E3D0954E6
uid           [  full  ] bob <bob@example.com>
sub   cv25519 2026-12-04 [E]
      00535C4E7241D3B6CD24363A4358F372415FEC25
```

The lines correspond to the parts of a key. `pub` is the primary key (`sec` in `-K`), `uid` is a user ID, and `sub` is a subkey (`ssb` in `-K`). The square brackets show the usages of the key (`S` for signing, `C` for certifying other keys, `E` for encryption, `A` for authentication) and the expiration date. The brackets on a `uid` line show how far the key can be trusted, with values such as `ultimate` (your own key), `full` (regarded as genuine) and `unknown` (not yet judged). [How trust works](../exchange/trust.md) explains what these values mean.

## Fingerprints and key IDs

Besides the email address, a key can be named by its fingerprint, or by a key ID made from the end of the fingerprint. The fingerprint is a 40-digit hexadecimal number computed from the content of the key, and it identifies the key uniquely. With `--fingerprint`, it is shown in groups of four digits so that it is easier to read.

```console
$ gpg --fingerprint alice
pub   ed25519 2026-12-04 [SC] [expires: 2029-12-03]
      2FD3 38D8 F81B 116C 9016  F77A 2458 8DED E66E 3739
uid           [ultimate] alice <alice@example.com>
sub   cv25519 2026-12-04 [E]
      31D5 95BE 1F52 8ACA 2807  F3F1 902A FD08 26DB 49E3
```

`--keyid-format long` shows key IDs with 16 digits. Do not use the short 8-digit key ID, because it is known that colliding keys can be created.

```console
$ gpg -k --keyid-format long alice
pub   ed25519/24588DEDE66E3739 2026-12-04 [SC] [expires: 2029-12-03]
      2FD338D8F81B116C9016F77A24588DEDE66E3739
uid                 [ultimate] alice <alice@example.com>
sub   cv25519/902AFD0826DB49E3 2026-12-04 [E]
      31D595BE1F528ACA2807F3F1902AFD0826DB49E3
```

## `--with-colons`: read the output from a script

The format of the output meant for humans can change between versions. When a script extracts key information, add `--with-colons` and read the colon-separated format.

```console
$ gpg -k --with-colons alice
tru::1:1796388423:1890994885:3:1:5
pub:u:255:22:24588DEDE66E3739:1796386885:1890994885::u:::scESC:::::ed25519:::0:
fpr:::::::::2FD338D8F81B116C9016F77A24588DEDE66E3739:
uid:u::::1796386885::60AEE28606FB474ABFECFC7305AB322CE01C5DF9::alice <alice@example.com>::::::::::0:
sub:u:255:18:902AFD0826DB49E3:1796386885::::::e:::::cv25519::
fpr:::::::::31D595BE1F528ACA2807F3F1902AFD0826DB49E3:
```

The first field is the record type (for example `pub`, `fpr`, `uid` or `sub`), and the tenth field of an `fpr` line is the fingerprint. If you want only the fingerprint, you can extract it like this.

```console
$ gpg -k --with-colons alice | awk -F: '$1 == "fpr" { print $10; exit }'
2FD338D8F81B116C9016F77A24588DEDE66E3739
```

## Viewing signatures

`--list-sigs` also shows the signatures on each key. A signature line starts with `sig` and tells you who made the signature and when.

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

A self-signature (`[self-signature]`) is a signature that the owner of the key made on their own user ID and subkeys. It appears alongside the signatures from other people. [`--quick-sign-key`: sign someone's key](../exchange/sign-key.md) explains what the signatures made by other people mean.
