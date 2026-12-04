# `--quick-add-key`: add a subkey

Sometimes you want to add a signing or authentication subkey to a key that has only an encryption subkey. A key for SSH authentication is one example. You add a subkey by naming the key with its fingerprint.

```console
$ FPR=$(gpg -k --with-colons alice | awk -F: '$1 == "fpr" { print $10; exit }')
gpg: checking the trustdb
gpg: marginals needed: 3  completes needed: 1  trust model: pgp
gpg: depth: 0  valid:   1  signed:   0  trust: 0-, 0q, 0n, 0m, 0f, 1u
gpg: next trustdb check due at 2029-12-03
$ echo $FPR
2FD338D8F81B116C9016F77A24588DEDE66E3739
```

If you run the command without further arguments, an encryption subkey is added. If you pass the algorithm, the usage and the expiration date after the fingerprint, you can create a subkey that suits the purpose. The next example adds a signing subkey and an authentication subkey.

```console
$ gpg --batch --pinentry-mode loopback --passphrase '' --quick-add-key $FPR ed25519 sign 1y
$ gpg --batch --pinentry-mode loopback --passphrase '' --quick-add-key $FPR ed25519 auth 1y
$ gpg -k --keyid-format long alice
pub   ed25519/24588DEDE66E3739 2026-12-04 [SC] [expires: 2029-12-03]
      2FD338D8F81B116C9016F77A24588DEDE66E3739
uid                 [ultimate] alice <alice@example.com>
sub   cv25519/902AFD0826DB49E3 2026-12-04 [E]
      31D595BE1F528ACA2807F3F1902AFD0826DB49E3
sub   ed25519/1F1A24023DA282BE 2026-12-04 [S] [expires: 2027-12-04]
      99F154D621C2DF65D3B76A8B1F1A24023DA282BE
sub   ed25519/CE3F3AF8AE9F08B3 2026-12-04 [A] [expires: 2027-12-04]
      71542F46E621EC5ACA845235CE3F3AF8AE9F08B3
```

A signing subkey (`[S]`) and an authentication subkey (`[A]`) have been added. The list shows expiration dates because the expiration was given as `1y`. This operation needs the passphrase of the primary key, so for a key with a passphrase, pinentry opens.

**Adding a subkey does not update the public key that other people already have.** A subkey is part of the public key, together with the primary key's signature on it, so you need to hand over the updated public key again. [`--export` / `--import`: share a public key](../exchange/export-import.md) explains how. If the other person's keyring still holds the old public key, they cannot verify signatures made with the new subkey, and they cannot encrypt to the new subkey.

## Expiration dates of subkeys

A subkey can have an expiration date of its own, separate from the primary key's. Before a subkey with an expiration date expires, extend the date or replace the subkey with a new one. The next page, [`--quick-set-expire`: extend the expiration date](expire.md), explains how to extend it.
