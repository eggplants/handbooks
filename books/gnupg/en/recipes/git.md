# Sign Git commits

In a team repository, anyone can change the author name of a commit with `git config user.name`. When you want to be sure that a commit really comes from the person it claims to, sign it with a GnuPG key.

```console
$ git config --global user.name alice
$ git config --global user.email alice@example.com
$ git config --global user.signingkey 2FD338D8F81B116C9016F77A24588DEDE66E3739
```

Set the key to sign with (a fingerprint or an email address) in `user.signingkey`. Git calls the `gpg` command to sign. If you use a `gpg` under a different name, specify it with `gpg.program`. The commit messages in this page's examples are Japanese lines meaning "Signed commit" and "Second commit".

```console
$ git init -q repo
$ cd repo
$ echo "# repo" > README.md
$ git add README.md
$ git commit -q -S -m "署名つきのコミット"
$ git log --show-signature -1
commit 62e094a9c52abcd61bfbe2b7c28a348998fafbcd
gpg: Signature made Fri Dec  4 12:47:06 2026 UTC
gpg:                using EDDSA key 2FD338D8F81B116C9016F77A24588DEDE66E3739
gpg: checking the trustdb
gpg: marginals needed: 3  completes needed: 1  trust model: pgp
gpg: depth: 0  valid:   1  signed:   0  trust: 0-, 0q, 0n, 0m, 0f, 1u
gpg: next trustdb check due at 2029-12-03
gpg: Good signature from "alice <alice@example.com>" [ultimate]
Author: alice <alice@example.com>
Date:   Fri Dec 4 12:47:06 2026 +0000

    署名つきのコミット
```

`-S` is the option that signs this commit. `git log --show-signature` prints the result of verifying the signature before the commit. If `Good signature` appears, you know that the signing key is Alice's and that the content of the commit has not changed since it was signed.

```console
$ git verify-commit HEAD; echo "exit code: $?"
gpg: Signature made Fri Dec  4 12:47:06 2026 UTC
gpg:                using EDDSA key 2FD338D8F81B116C9016F77A24588DEDE66E3739
gpg: Good signature from "alice <alice@example.com>" [ultimate]
exit code: 0
```

## Not typing `-S` every time

If you set `commit.gpgsign` to `true`, every commit is signed.

```console
$ git config --global commit.gpgsign true
$ echo more >> README.md
$ git commit -q -a -m "二つ目のコミット"
$ git log --format='%h %G? %s'
f18d465 G 二つ目のコミット
62e094a G 署名つきのコミット
```

`%G?` shows the state of the signature, and `G` means a good signature.

## Signing tags too

Sign release tags with `git tag -s`.

```console
$ git tag -s v1.0 -m "v1.0"
$ git tag -v v1.0 2>&1 | grep -E 'Good signature|BAD signature'
gpg: Good signature from "alice <alice@example.com>" [ultimate]
```

**To verify a signature, the signer's public key must be in the verifier's keyring.** If someone who does not have the public key runs `git log --show-signature`, they see `Can't check signature: No public key`. [Key exchange and trust](../exchange/README.md) explained how to distribute public keys.
