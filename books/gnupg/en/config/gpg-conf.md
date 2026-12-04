# `gpg.conf`: set default options

It is tedious to add `--keyid-format long` every time, or to name the signing key with `--local-user`. If you write the options you give on the command line in `~/.gnupg/gpg.conf`, you can leave them out of each command.

To write an option, drop the `--` from its name and put one option on each line. For an option that takes an argument, write the value after the name, separated by a space. A line that starts with `#` is a comment.

```console
$ cat ~/.gnupg/gpg.conf
# Show key IDs with 16 digits
keyid-format long
# Add myself as a recipient every time I encrypt
encrypt-to alice@example.com
# Set the key to sign with
default-key alice@example.com
$ gpg -k
gpg: checking the trustdb
gpg: marginals needed: 3  completes needed: 1  trust model: pgp
gpg: depth: 0  valid:   1  signed:   1  trust: 0-, 0q, 0n, 0m, 0f, 1u
gpg: depth: 1  valid:   1  signed:   0  trust: 1-, 0q, 0n, 0m, 0f, 0u
gpg: next trustdb check due at 2029-12-03
[keyboxd]
---------
pub   ed25519/25FF3E7E3D0954E6 2026-12-04 [SC] [expires: 2029-12-03]
      0774F30D5E03358C58E3EB6D25FF3E7E3D0954E6
uid                 [  full  ] bob <bob@example.com>
sub   cv25519/4358F372415FEC25 2026-12-04 [E]
      00535C4E7241D3B6CD24363A4358F372415FEC25

pub   ed25519/24588DEDE66E3739 2026-12-04 [SC] [expires: 2029-12-03]
      2FD338D8F81B116C9016F77A24588DEDE66E3739
uid                 [ultimate] alice <alice@example.com>
sub   cv25519/902AFD0826DB49E3 2026-12-04 [E]
      31D595BE1F528ACA2807F3F1902AFD0826DB49E3
```

`keyid-format long` took effect, and the key IDs in the listing now have 16 digits.

## Commonly used settings

| Setting | Effect |
|---|---|
| `keyid-format long` | Shows key IDs with 16 digits |
| `default-key <key>` | Sets the signing key used when you leave out `-u` |
| `encrypt-to <key>` | Adds the given key as a recipient every time you encrypt |
| `armor` | Always outputs text (`--armor`) |
| `with-fingerprint` | Always shows the fingerprint in listings |

You can override the values in the configuration file on the command line. To cancel a setting such as `encrypt-to`, use `--no-encrypt-to`.

```console
$ echo hello | gpg --batch --encrypt --recipient bob@example.com --no-encrypt-to | gpg --list-packets 2>/dev/null | grep -c 'pubkey enc'
1
```
