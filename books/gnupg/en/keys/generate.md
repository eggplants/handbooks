# `--quick-gen-key`: create a key with a chosen algorithm and expiration date

A key made from a user ID alone is enough for most purposes. When you want to create keys to suit different purposes, pass the algorithm, the usage and the expiration date after the user ID, in that order.

```console
$ gpg --quick-gen-key <user-id> [<algo> [<usage> [<expire>]]]
```

If you specify the algorithm or the usage, only a primary key is created, with no subkey. If you want to choose an expiration date but still get both a primary key and a subkey, pass `default` for the algorithm and the usage. Here is an example that changes only the expiration date.

```console
$ gpg --batch --pinentry-mode loopback --passphrase '' --quick-gen-key 'alice <alice@example.com>' default default 1y
gpg: directory '/home/alice/.gnupg' created
gpg: /home/alice/.gnupg/trustdb.gpg: trustdb created
gpg: directory '/home/alice/.gnupg/openpgp-revocs.d' created
gpg: revocation certificate stored as '/home/alice/.gnupg/openpgp-revocs.d/F740A8B8C71FA976B09E15F7324E74FA0E6B087A.rev'
$ gpg -K --keyid-format long
gpg: checking the trustdb
gpg: marginals needed: 3  completes needed: 1  trust model: pgp
gpg: depth: 0  valid:   1  signed:   0  trust: 0-, 0q, 0n, 0m, 0f, 1u
gpg: next trustdb check due at 2027-12-04
[keyboxd]
---------
sec   ed25519/324E74FA0E6B087A 2026-12-04 [SC] [expires: 2027-12-04]
      F740A8B8C71FA976B09E15F7324E74FA0E6B087A
uid                 [ultimate] alice <alice@example.com>
ssb   cv25519/3A691A761387B86A 2026-12-04 [E]
      EA6EA41F891BECA0D1765E673A691A761387B86A
```

You write the expiration date as a number and a unit, such as `2y` (2 years), `6m` (6 months) or `30d` (30 days). A date such as `2027-12-31` also works. If you pass `never`, the key has no expiration date. You can also change the expiration date after you create the key. [`--quick-set-expire`: extend the expiration date](expire.md) explains how.

## Choosing the algorithm

You pass the algorithm as a name such as `default`, `rsa3072`, `rsa4096` or `ed25519`. The names mean the following.

| Argument | Key that is created |
|---|---|
| `default` | An Ed25519 primary key and a Curve25519 subkey for encryption |
| `rsa4096` and similar | An RSA key. Only a primary key is created |
| `ed25519` | An elliptic-curve key for signing. Only a primary key is created |
| `pqc` | A key with an encryption subkey that uses the post-quantum algorithm Kyber |

If you exchange keys with a `gpg` in an old environment, you may choose RSA, which is widely supported. If you have no such correspondents, `default` is enough.

If you do not want to use cryptography that quantum computers might break in the future, specify `pqc`.

```console
$ gpg --batch --pinentry-mode loopback --passphrase '' --quick-gen-key 'pq <pq@example.com>' pqc
gpg: revocation certificate stored as '/home/alice/.gnupg/openpgp-revocs.d/734D6C44109ABD724D1B60225C1AEA1C2B4AB1C5.rev'
$ gpg -K pq@example.com
gpg: checking the trustdb
gpg: marginals needed: 3  completes needed: 1  trust model: pgp
gpg: depth: 0  valid:   2  signed:   0  trust: 0-, 0q, 0n, 0m, 0f, 2u
gpg: next trustdb check due at 2027-12-04
sec   brainpoolP384r1 2026-12-04 [SC] [expires: 2029-12-03]
      734D6C44109ABD724D1B60225C1AEA1C2B4AB1C5
uid           [ultimate] pq <pq@example.com>
ssb   ky768_bp256 2026-12-04 [E]
      5B37C136A44CBC8DFF41914BCB419F535A324ACBB9DB9663E81ED3F7FE5998A5
```

The primary key uses the Brainpool P-384 curve, and the encryption subkey combines Kyber (ML-KEM) with Brainpool. A `pqc` key can be used for encryption only by a `gpg` that supports Kyber. Check that your correspondents are not using an old `gpg` before you use it.

## Choosing the usage

For the usage you can pass `sign`, `encr`, `auth` or `cert`. To give more than one, separate them with commas, as in `sign,auth`. Use `cert` to create a primary key that only signs other keys.

```console
$ gpg --batch --pinentry-mode loopback --passphrase '' --quick-gen-key 'erin <erin@example.com>' rsa4096 sign 1y
gpg: revocation certificate stored as '/home/alice/.gnupg/openpgp-revocs.d/D0C13DD7BCA12DCEEB49E3366366394E554A7C6E.rev'
$ gpg -k erin@example.com
gpg: checking the trustdb
gpg: marginals needed: 3  completes needed: 1  trust model: pgp
gpg: depth: 0  valid:   3  signed:   0  trust: 0-, 0q, 0n, 0m, 0f, 3u
gpg: next trustdb check due at 2027-12-04
pub   rsa4096 2026-12-04 [SC] [expires: 2027-12-04]
      D0C13DD7BCA12DCEEB49E3366366394E554A7C6E
uid           [ultimate] erin <erin@example.com>
```

A key created with only `sign` as its usage cannot be used as an encryption recipient. To make it one, you need to add a subkey for encryption. [`--quick-add-key`: add a subkey](subkey.md) explains how.

## `--full-gen-key`: create a key by answering questions

`--full-generate-key` (`--full-gen-key`) asks interactively for the algorithm, the key length, the expiration date and the user ID. You can decide while looking at the choices, but that is hard to show in a step-by-step guide like this one, so in practice the arguments of `--quick-gen-key` often do the job.
