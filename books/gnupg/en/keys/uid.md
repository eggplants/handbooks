# `--quick-add-uid` / `--quick-revoke-uid`: add and remove user IDs

If you want to add a work email address, or drop an address you no longer use, you do not need to create a new key. You can simply add or remove user IDs.

```console
$ FPR=$(gpg -k --with-colons alice | awk -F: '$1 == "fpr" { print $10; exit }')
gpg: checking the trustdb
gpg: marginals needed: 3  completes needed: 1  trust model: pgp
gpg: depth: 0  valid:   1  signed:   0  trust: 0-, 0q, 0n, 0m, 0f, 1u
gpg: next trustdb check due at 2029-12-03
$ gpg --batch --quick-add-uid $FPR 'Alice Example <alice@work.example.com>'
$ gpg -k alice
pub   ed25519 2026-12-04 [SC] [expires: 2029-12-03]
      2FD338D8F81B116C9016F77A24588DEDE66E3739
uid           [ unknown] Alice Example <alice@work.example.com>
uid           [ultimate] alice <alice@example.com>
sub   cv25519 2026-12-04 [E]
      31D595BE1F528ACA2807F3F1902AFD0826DB49E3
```

In the listing right after you add it, the validity of the new user ID shows as `[ unknown]`. That is because the trust database has not been recalculated yet; once `gpg` has done the calculation, the user IDs on your own key become `ultimate`. A user ID is also what other people sign to vouch that it belongs to you.

To remove one, use `--quick-revoke-uid`. Here **you must pass the whole user ID exactly, character for character.** The email address part alone does not match.

```console
$ gpg --batch --quick-revoke-uid $FPR 'alice@work.example.com'
gpg: revoking the user ID failed: No user ID
$ gpg --batch --quick-revoke-uid $FPR 'Alice Example <alice@work.example.com>'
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
$ gpg -k --list-options show-unusable-uids alice
pub   ed25519 2026-12-04 [SC] [expires: 2029-12-03]
      2FD338D8F81B116C9016F77A24588DEDE66E3739
uid           [ultimate] alice <alice@example.com>
uid           [ revoked] Alice Example <alice@work.example.com>
sub   cv25519 2026-12-04 [E]
      31D595BE1F528ACA2807F3F1902AFD0826DB49E3
```

The first command failed with `No user ID`. The next command passed the complete user ID, so the revocation worked. A revoked user ID no longer appears in the normal listing, but it is not erased from the key. With `--list-options show-unusable-uids`, it appears as `[ revoked]`. If you distribute the public key again, the other person's `gpg` also stops using that user ID.
