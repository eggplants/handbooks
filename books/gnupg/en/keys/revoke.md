# `--gen-revoke`: create a revocation certificate

Suppose you leave your laptop on a train. Even if the key has a passphrase, someone who finds the laptop may still break it given enough time. You want a way to tell the world that you no longer use this key. That is what a revocation certificate is.

![Once a revocation certificate is imported into someone's keyring, that key is treated as revoked](../images/revoke.svg)

A revocation certificate is a signed declaration about a key saying "please do not use this key", and it is made with the secret key. Once someone imports it, their `gpg` refuses to encrypt to that key. **A revocation certificate has already been created automatically when you created the key.**

```console
$ ls ~/.gnupg/openpgp-revocs.d/
2FD338D8F81B116C9016F77A24588DEDE66E3739.rev
```

The file `<fingerprint>.rev` in `~/.gnupg/openpgp-revocs.d/` is the revocation certificate of that key. The top of the file contains a note on how to handle it.

```console
$ head -8 ~/.gnupg/openpgp-revocs.d/*.rev
This is a revocation certificate for the OpenPGP key:

pub   ed25519 2026-12-04 [SC] [expires: 2029-12-03]
      2FD338D8F81B116C9016F77A24588DEDE66E3739
uid          alice <alice@example.com>

A revocation certificate is a kind of "kill switch" to publicly
declare that a key shall not anymore be used.  It is not possible
```

Importing this certificate revokes the key irreversibly, so a `:` has been put at the start of the first line, which keeps the file from being imported as it is. When you want to use it, delete the `:` at the start of the `BEGIN` line. **Keep the revocation certificate in a safe place separate from the secret key.** If you lose the secret key, you cannot create a new certificate with it.

## Trying out the effect of revocation

To see the effect of revocation, create a separate keyring that holds only Alice's public key, and import the certificate there.

```console
$ F=$(gpg -k --with-colons alice | awk -F: '$1 == "fpr" { print $10; exit }')
gpg: checking the trustdb
gpg: marginals needed: 3  completes needed: 1  trust model: pgp
gpg: depth: 0  valid:   1  signed:   0  trust: 0-, 0q, 0n, 0m, 0f, 1u
gpg: next trustdb check due at 2029-12-03
$ gpg --export --armor alice > alice.pub.asc
$ mkdir -m 700 /tmp/h2 && gpg --homedir /tmp/h2 --import alice.pub.asc
gpg: keybox '/tmp/h2/pubring.kbx' created
gpg: /tmp/h2/trustdb.gpg: trustdb created
gpg: key 24588DEDE66E3739: public key "alice <alice@example.com>" imported
gpg: Total number processed: 1
gpg:               imported: 1
$ sed 's/^:-----BEGIN/-----BEGIN/' ~/.gnupg/openpgp-revocs.d/$F.rev > revoke.asc
$ gpg --homedir /tmp/h2 --import revoke.asc
gpg: key 24588DEDE66E3739: "alice <alice@example.com>" revocation certificate imported
gpg: Total number processed: 1
gpg:    new key revocations: 1
gpg: no ultimately trusted keys found
$ gpg --homedir /tmp/h2 -k alice
pub   ed25519 2026-12-04 [SC] [revoked: 2026-12-04]
      2FD338D8F81B116C9016F77A24588DEDE66E3739
uid           [ revoked] alice <alice@example.com>
$ echo hello | gpg --homedir /tmp/h2 --encrypt --recipient alice
gpg: alice: skipped: No public key
gpg: [stdin]: encryption failed: No public key
```

The key line now shows `[revoked]`, and the encryption was refused. Revocation takes effect only in the keyring where it was imported. To let everyone know, hand the revoked public key to other people or send it to a keyserver.

## `--gen-revoke`: create one by hand

The automatically created certificate can be used without the passphrase, and it sits on disk under `~/.gnupg/`. When you want to put one somewhere else, or create a new one with a stated reason, create it with `--gen-revoke`.

```console
$ gpg --output revoke.asc --gen-revoke alice@example.com
```

When you run it, `gpg` asks for a reason (`0` for no reason given, `1` for a compromised key, `2` for replacement by a new key, and `3` for a key that is no longer used) and for an optional description. **`--gen-revoke` is interactive, and with `--batch` it fails with `can't do this in batch mode`.** When you use it from a script, pass the answers with `--command-fd`.

```console
$ printf 'y\n1\nlost laptop\n\ny\n' | gpg --no-tty --pinentry-mode loopback --passphrase '' --command-fd 0 --output revoke2.asc --gen-revoke alice
$ head -2 revoke2.asc
-----BEGIN PGP PUBLIC KEY BLOCK-----
Comment: This is a revocation certificate
```

Store the certificate you created somewhere separate from the secret key, for example by printing it and putting it in a safe.
