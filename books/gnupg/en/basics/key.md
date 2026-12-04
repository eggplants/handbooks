# `--quick-gen-key`: create your own key

The first thing to do is create your own key. Pass a name and an email address as the user ID.

```console
$ gpg --quick-gen-key 'alice <alice@example.com>'
```

If you run this in a terminal as it is, a prompt for a passphrase opens. The passphrase protects the secret key: if the key file is stolen, it cannot simply be used without the passphrase. If you forget it, the secret key becomes unusable and there is no way to recover it.

The examples below use a form that creates the key without opening a prompt. It leaves the passphrase empty, so do not copy it outside of experiments.

```console
$ gpg --batch --pinentry-mode loopback --passphrase '' --quick-gen-key 'alice <alice@example.com>'
gpg: directory '/home/alice/.gnupg' created
gpg: /home/alice/.gnupg/trustdb.gpg: trustdb created
gpg: directory '/home/alice/.gnupg/openpgp-revocs.d' created
gpg: revocation certificate stored as '/home/alice/.gnupg/openpgp-revocs.d/76DFA879F55A0530A83E98F728D51719E6AB20D3.rev'
```

`--pinentry-mode loopback` skips the prompt and uses the value given with `--passphrase` instead. When the command runs, it creates `~/.gnupg` in your home directory. Inside it are the trust database (`trustdb.gpg`) and a revocation certificate (a `.rev` file under `openpgp-revocs.d/`). A revocation certificate is a document that makes a key unusable; [`--gen-revoke`: create a revocation certificate](../keys/revoke.md) explains it.

You can see the new key with `--list-secret-keys` (`-K` for short).

```console
$ gpg -K
gpg: checking the trustdb
gpg: marginals needed: 3  completes needed: 1  trust model: pgp
gpg: depth: 0  valid:   1  signed:   0  trust: 0-, 0q, 0n, 0m, 0f, 1u
gpg: next trustdb check due at 2029-12-03
[keyboxd]
---------
sec   ed25519 2026-12-04 [SC] [expires: 2029-12-03]
      76DFA879F55A0530A83E98F728D51719E6AB20D3
uid           [ultimate] alice <alice@example.com>
ssb   cv25519 2026-12-04 [E]
      C9A541A10FE1A7ED50A2C8525C4B6A6F6F68F0AB
```

The `sec` line is the primary key, whose secret half is present, and the `ssb` line is its subkey. `ed25519` and `cv25519` are key algorithms. When you give `--quick-gen-key` only a user ID, it creates an Ed25519 primary key for signing (S) and certifying other keys (C), and a Curve25519 subkey for encryption (E). `expires` is the expiration date of the key, which is three years from now unless you specify one. The long 40-digit hexadecimal number is the key's fingerprint, which identifies the key uniquely.

[`--quick-gen-key`: create a key with a chosen algorithm and expiration date](../keys/generate.md) explains how to control how the key is created in more detail.
