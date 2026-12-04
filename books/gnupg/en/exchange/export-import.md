# `--export` / `--import`: share a public key

Suppose Bob tells Alice, "I will send you my public key, so please encrypt the file and send it back to me." Bob writes his public key to a file, and Alice imports that file.

On Bob's side, `--export` writes out the public key. The output is binary, so if you attach it to an email, add `--armor` (`-a`) to make it text.

```console
$ export GNUPGHOME=$HOME/bobhome
$ gpg --armor --export bob@example.com > bob.pub.asc
$ head -4 bob.pub.asc
-----BEGIN PGP PUBLIC KEY BLOCK-----

mDMEaxKwRRYJKwYBBAHaRw8BAQdAa6steTGkMtxCaCbGYtCnmpCTsbLhCT01S6y5
Q6T99Ky0FWJvYiA8Ym9iQGV4YW1wbGUuY29tPoi1BBMWCgBdFiEEB3TzDV4DNYxY
```

`--export` does not output the secret key. It is a public key, so you may send it by email or publish it on the web.

On Alice's side, check the contents of the file before importing it. `--show-keys` lists what the file contains without importing it.

```console
$ export GNUPGHOME=$HOME/.gnupg
$ gpg --show-keys bob.pub.asc
pub   ed25519 2026-12-04 [SC] [expires: 2029-12-03]
      0774F30D5E03358C58E3EB6D25FF3E7E3D0954E6
uid                      bob <bob@example.com>
sub   cv25519 2026-12-04 [E]
      00535C4E7241D3B6CD24363A4358F372415FEC25
```

When you have confirmed that it is the key you expected, import it with `--import`.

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

Right after the import, the validity of the key is `unknown`. If you try to use it as an encryption recipient in this state, `gpg` asks for confirmation. [`--quick-sign-key`: sign someone's key](sign-key.md) explains how it asks and how to resolve it. Importing the same file twice does not duplicate the key.

```console
$ gpg --import bob.pub.asc
gpg: key 25FF3E7E3D0954E6: "bob <bob@example.com>" not changed
gpg: Total number processed: 1
gpg:              unchanged: 1
```

`unchanged: 1` appears, and the keyring does not change. If the key has gained new subkeys, user IDs or signatures, the differences are imported. When you hand out a public key whose expiration date you have extended, the other person can receive it with the same `--import`.

## Exporting a secret key

`--export-secret-keys` outputs the secret key. Use it when you move a key to another machine or make a backup.

```console
$ gpg --export-secret-keys --armor alice@example.com > alice.sec.asc
```

What is output is the secret key protected by its passphrase. If the key has an empty passphrase, though, anyone who gets the file can use it as it is. **Do not attach this file to an email like a public key, and do not leave it as it is in the cloud.** [Back up your keys and move them to another machine](../recipes/migrate.md) explains how to back up keys.
