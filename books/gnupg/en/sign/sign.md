# `--sign` / `--clearsign` / `--detach-sign`: choose a signature format

There are three ways to attach a signature. Choose one according to how you want to handle the file after signing. The sample file holds a single line of Japanese text that reads "Minutes for December 2026".

```console
$ printf '2026 年 12 月の議事録\n' > minutes.txt
$ gpg --sign minutes.txt
$ gpg --clearsign minutes.txt
$ gpg --detach-sign minutes.txt
$ ls -l minutes.txt*
-rw-rw-rw- 1 alice alice  28 Dec  4 12:47 minutes.txt
-rw-rw-rw- 1 alice alice 342 Dec  4 12:47 minutes.txt.asc
-rw-rw-rw- 1 alice alice 204 Dec  4 12:47 minutes.txt.gpg
-rw-rw-rw- 1 alice alice 147 Dec  4 12:47 minutes.txt.sig
```

| Format | Command | Resulting file | Characteristics |
|---|---|---|---|
| Embedded | `--sign` | `minutes.txt.gpg` | The text and the signature become one binary file. You need `gpg` to read it |
| Cleartext | `--clearsign` | `minutes.txt.asc` | The text stays readable as it is. You can paste it into an email body |
| Detached | `--detach-sign` | `minutes.txt.sig` | A separate file that holds only the signature. The text is unchanged |

## `--sign`: combine the text and the signature

`--sign` (`-s`) compresses the text, adds the signature and writes everything into one file. You have to open the output with `gpg`, and extracting the content also checks its signature at the same time.

```console
$ gpg --decrypt minutes.txt.gpg
2026 年 12 月の議事録
gpg: Signature made Fri Dec  4 12:47:09 2026 UTC
gpg:                using EDDSA key 2FD338D8F81B116C9016F77A24588DEDE66E3739
gpg: checking the trustdb
gpg: marginals needed: 3  completes needed: 1  trust model: pgp
gpg: depth: 0  valid:   1  signed:   1  trust: 0-, 0q, 0n, 0m, 0f, 1u
gpg: depth: 1  valid:   1  signed:   0  trust: 1-, 0q, 0n, 0m, 0f, 0u
gpg: next trustdb check due at 2029-12-03
gpg: Good signature from "alice <alice@example.com>" [ultimate]
```

`--decrypt` also works on a signed file: it outputs the text and verifies the signature.

## `--clearsign`: sign while keeping the text readable

`--clearsign` keeps the text as it is and adds the signature around it. People can read it with their own eyes, so it suits emails, notices and release notes.

```console
$ cat minutes.txt.asc
-----BEGIN PGP SIGNED MESSAGE-----
Hash: SHA512

2026 年 12 月の議事録
-----BEGIN PGP SIGNATURE-----

iJEEARYKADkWIQQv0zjY+BsRbJAW93okWI3t5m43OQUCaxK2TRsUgAAAAAAEAA5t
YW51MiwyLjUrMS4xMiwyLDIACgkQJFiN7eZuNzmyVgD8CGdw/y8yo/Ffr8YKhuzC
dal6mzR4wItoEms2zkCK03MA/3BAp/Po3+Bze8mlaJ1rPk/XxrHu2YB0kz2XfamU
ddsI
=8w7l
-----END PGP SIGNATURE-----
$ gpg --verify minutes.txt.asc
gpg: Signature made Fri Dec  4 12:47:09 2026 UTC
gpg:                using EDDSA key 2FD338D8F81B116C9016F77A24588DEDE66E3739
gpg: Good signature from "alice <alice@example.com>" [ultimate]
gpg: WARNING: not a detached signature; file 'minutes.txt' was NOT verified!
```

`WARNING: not a detached signature` appears after the verification has succeeded. When you give `--verify` only a signature, `gpg` looks for a file whose name is the signature file's name minus the extension (`.asc`, `.sig` or `.gpg`), as the data of a detached signature. Here there was a `minutes.txt` next to it, so the warning tells you that this file was not verified. A cleartext signature contains the text itself, so this warning does not affect the verification of the signature.

**If someone edits a document in which you pasted a cleartext signature, verification fails.** When you paste, take care that line wrapping and trailing spaces do not change.

## `--detach-sign`: put the signature in a separate file

`--detach-sign` (`-b`) leaves the text unchanged and outputs only the signature, as a `.sig` file. With `--armor`, you get a text-format `.asc` file.

```console
$ gpg --armor --detach-sign --output minutes.txt.sig.asc minutes.txt
$ cat minutes.txt.sig.asc
-----BEGIN PGP SIGNATURE-----

iJEEABYKADkWIQQv0zjY+BsRbJAW93okWI3t5m43OQUCaxK2TRsUgAAAAAAEAA5t
YW51MiwyLjUrMS4xMiwyLDIACgkQJFiN7eZuNzlymwD/cTD2ALM6yLwLiecfNsWv
ruMhXJ2Hfz4l1a6kpF8UEOcBAKn+wo6c5njZrLKawH/UpALlqUcEtxr1dIWEg+MI
98EE
=ZYCm
-----END PGP SIGNATURE-----
```

Signatures on released files are often in this form. The recipient checks with `--verify <signature> <file>`.

## Choosing the key to sign with

When you have several secret keys and specify neither `-u` nor `default-key`, `gpg` automatically picks a key from the keyring to sign with. You can choose the key with `--local-user` (`-u`). The next example first creates a new key with the `work` email address, and then signs.

```console
$ gpg --batch --pinentry-mode loopback --passphrase '' --quick-gen-key 'alice <alice@work.example.com>' > /dev/null 2>&1
$ gpg --detach-sign --output minutes2.sig minutes.txt
$ gpg --verify minutes2.sig minutes.txt
gpg: Signature made Fri Dec  4 12:47:09 2026 UTC
gpg:                using EDDSA key 2FD338D8F81B116C9016F77A24588DEDE66E3739
gpg: checking the trustdb
gpg: marginals needed: 3  completes needed: 1  trust model: pgp
gpg: depth: 0  valid:   2  signed:   1  trust: 0-, 0q, 0n, 0m, 0f, 2u
gpg: depth: 1  valid:   1  signed:   0  trust: 1-, 0q, 0n, 0m, 0f, 0u
gpg: next trustdb check due at 2029-12-03
gpg: Good signature from "alice <alice@example.com>" [ultimate]
$ gpg --local-user alice@example.com --detach-sign --output minutes3.sig minutes.txt
$ gpg --verify minutes3.sig minutes.txt
gpg: Signature made Fri Dec  4 12:47:09 2026 UTC
gpg:                using EDDSA key 2FD338D8F81B116C9016F77A24588DEDE66E3739
gpg:                issuer "alice@example.com"
gpg: Good signature from "alice <alice@example.com>" [ultimate]
```

The signature made without `-u` came from the original key, not from the newly created one. `gpg` automatically picks the first key that can be used to sign, going through the keyring in order. A key without a secret key, an expired key and a revoked key cannot be used to sign. The `gpg -K` listing is in keyring order too.

A `keyboxd` keyring is ordered by the fingerprint of the primary key, not by the order in which the keys were created. Whether a newly created key comes before the original one depends on its fingerprint, so the result can change each time you create a key. In the traditional `pubring.kbx`, keys are in the order they were added.

**To avoid signing with an unintended key, when you have several secret keys, decide which key to use with `default-key` in `gpg.conf` or with `-u`.**
