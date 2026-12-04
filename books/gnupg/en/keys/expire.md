# `--quick-set-expire`: extend the expiration date

Extend the expiration date of a key before it passes. A key that has expired can no longer be used as an encryption recipient, so if the receiver's key has expired, the sender cannot encrypt.

`gpg` has an option, `--faked-system-time`, that runs it with a false clock. With it, you can test today what happens after a key has expired. Alice's key expires three years from now, on 2029-12-03. Now try encrypting with a date after that.

```console
$ gpg -k alice
gpg: checking the trustdb
gpg: marginals needed: 3  completes needed: 1  trust model: pgp
gpg: depth: 0  valid:   1  signed:   0  trust: 0-, 0q, 0n, 0m, 0f, 1u
gpg: next trustdb check due at 2029-12-03
pub   ed25519 2026-12-04 [SC] [expires: 2029-12-03]
      2FD338D8F81B116C9016F77A24588DEDE66E3739
uid           [ultimate] alice <alice@example.com>
sub   cv25519 2026-12-04 [E]
      31D595BE1F528ACA2807F3F1902AFD0826DB49E3
$ echo hello | gpg --faked-system-time 20300101T000000 --encrypt --recipient alice > /dev/null
gpg: WARNING: running with faked system time: 2030-01-01 00:00:00
gpg: alice: skipped: Unusable public key
gpg: [stdin]: encryption failed: Unusable public key
```

`Unusable public key` appears, and the encryption fails. Extend the expiration date before the key expires. Pass the fingerprint and the new expiration date.

```console
$ FPR=$(gpg -k --with-colons alice | awk -F: '$1 == "fpr" { print $10; exit }')
$ gpg --batch --pinentry-mode loopback --passphrase '' --quick-set-expire $FPR 5y
$ gpg -k alice
gpg: checking the trustdb
gpg: marginals needed: 3  completes needed: 1  trust model: pgp
gpg: depth: 0  valid:   1  signed:   0  trust: 0-, 0q, 0n, 0m, 0f, 1u
gpg: next trustdb check due at 2031-12-03
pub   ed25519 2026-12-04 [SC] [expires: 2031-12-03]
      2FD338D8F81B116C9016F77A24588DEDE66E3739
uid           [ultimate] alice <alice@example.com>
sub   cv25519 2026-12-04 [E]
      31D595BE1F528ACA2807F3F1902AFD0826DB49E3
$ echo hello | gpg --faked-system-time 20300101T000000 --encrypt --recipient alice > /dev/null
gpg: WARNING: running with faked system time: 2030-01-01 00:00:00
```

This time the encryption works even with a date in 2030. The line `gpg: WARNING: running with faked system time` is a warning that shows that `--faked-system-time` was used.

## Expiration dates of subkeys

In the first listing, the `pub` line shows `expires` but the `sub` line does not. **A subkey created by `--quick-gen-key` has no expiration date of its own.** A subkey can be used only while the primary key is usable, so extending the primary key's expiration date is enough.

To give a subkey its own expiration date, pass the fingerprint of that subkey as the third argument of `--quick-set-expire`. If you pass `*`, all subkeys are affected.

```console
$ gpg --batch --pinentry-mode loopback --passphrase '' --quick-set-expire $FPR 1y '*'
$ gpg -k alice
gpg: checking the trustdb
gpg: marginals needed: 3  completes needed: 1  trust model: pgp
gpg: depth: 0  valid:   1  signed:   0  trust: 0-, 0q, 0n, 0m, 0f, 1u
gpg: next trustdb check due at 2031-12-03
pub   ed25519 2026-12-04 [SC] [expires: 2031-12-03]
      2FD338D8F81B116C9016F77A24588DEDE66E3739
uid           [ultimate] alice <alice@example.com>
sub   cv25519 2026-12-04 [E] [expires: 2027-12-04]
      31D595BE1F528ACA2807F3F1902AFD0826DB49E3
```

If you set the expiration date to `never`, the key never expires.

**After extending the expiration date, distribute your public key again.** The expiration date of a public key you handed out earlier stays the old one until the other person imports the new public key. [`--export` / `--import`: share a public key](../exchange/export-import.md) explains how to distribute it again.
