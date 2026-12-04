# Back up your keys and move them to another machine

When you switch to a new machine, or when you back up your keys, export the secret key and the trust settings. If you have the secret key file, not just the public key, you can reproduce a state in which the key is usable.

Create a key with a passphrase and export it.

```console
$ gpg --batch --pinentry-mode loopback --passphrase 'secret' --quick-gen-key 'dan <dan@example.com>'
gpg: directory '/home/alice/.gnupg' created
gpg: /home/alice/.gnupg/trustdb.gpg: trustdb created
gpg: directory '/home/alice/.gnupg/openpgp-revocs.d' created
gpg: revocation certificate stored as '/home/alice/.gnupg/openpgp-revocs.d/F654F198B5DBB2B5CD3F1A36F8897F591D38F253.rev'
$ gpg --batch --pinentry-mode loopback --passphrase 'secret' --armor --export-secret-keys dan@example.com > dan.sec.asc
$ gpg --export-ownertrust > ownertrust.txt
$ ls -l dan.sec.asc ownertrust.txt
-rw-rw-rw- 1 alice alice 939 Dec  4 12:47 dan.sec.asc
-rw-rw-rw- 1 alice alice 163 Dec  4 12:47 ownertrust.txt
```

`dan.sec.asc` is the secret key, and `ownertrust.txt` holds the owner trust settings. **Even though `dan.sec.asc` is protected by a passphrase, do not leave it where it might be stolen.** Keep it on encrypted external storage or on offline media.

To play the part of the destination machine, import into an empty home directory.

```console
$ mkdir -m 700 /tmp/newpc
$ export GNUPGHOME=/tmp/newpc
$ gpg --batch --pinentry-mode loopback --passphrase 'secret' --import dan.sec.asc
gpg: keybox '/tmp/newpc/pubring.kbx' created
gpg: /tmp/newpc/trustdb.gpg: trustdb created
gpg: key F8897F591D38F253: public key "dan <dan@example.com>" imported
gpg: key F8897F591D38F253: secret key imported
gpg: Total number processed: 1
gpg:               imported: 1
gpg:       secret keys read: 1
gpg:   secret keys imported: 1
$ gpg -K
/tmp/newpc/pubring.kbx
----------------------
sec   ed25519 2026-12-04 [SC] [expires: 2029-12-03]
      F654F198B5DBB2B5CD3F1A36F8897F591D38F253
uid           [ unknown] dan <dan@example.com>
ssb   cv25519 2026-12-04 [E]
      8B4B05B7A50B915CC26168DABB06C0AFC80E0996
```

The key has been moved. The validity is `unknown` because the owner trust has not been moved yet.

```console
$ gpg --import-ownertrust < ownertrust.txt
gpg: inserting ownertrust of 6
$ gpg -K
gpg: checking the trustdb
gpg: marginals needed: 3  completes needed: 1  trust model: pgp
gpg: depth: 0  valid:   1  signed:   0  trust: 0-, 0q, 0n, 0m, 0f, 1u
gpg: next trustdb check due at 2029-12-03
/tmp/newpc/pubring.kbx
----------------------
sec   ed25519 2026-12-04 [SC] [expires: 2029-12-03]
      F654F198B5DBB2B5CD3F1A36F8897F591D38F253
uid           [ultimate] dan <dan@example.com>
ssb   cv25519 2026-12-04 [E]
      8B4B05B7A50B915CC26168DABB06C0AFC80E0996
```

Your own key is `ultimate` again.

## Moving only the subkeys of a secret key

You can also keep the primary key in a safe place and put only the subkeys on the machine you use every day. `--export-secret-subkeys` exports only the secret subkeys.

```console
$ unset GNUPGHOME
$ gpg --batch --pinentry-mode loopback --passphrase 'secret' --armor --export-secret-subkeys dan@example.com > dan.sub.asc
$ rm -rf /tmp/laptop; mkdir -m 700 /tmp/laptop
$ GNUPGHOME=/tmp/laptop gpg --batch --pinentry-mode loopback --passphrase 'secret' --import dan.sub.asc
gpg: keybox '/tmp/laptop/pubring.kbx' created
gpg: /tmp/laptop/trustdb.gpg: trustdb created
gpg: key F8897F591D38F253: public key "dan <dan@example.com>" imported
gpg: To migrate 'secring.gpg', with each smartcard, run: gpg --card-status
gpg: key F8897F591D38F253: secret key imported
gpg: Total number processed: 1
gpg:               imported: 1
gpg:       secret keys read: 1
gpg:   secret keys imported: 1
$ GNUPGHOME=/tmp/laptop gpg -K
/tmp/laptop/pubring.kbx
-----------------------
sec#  ed25519 2026-12-04 [SC] [expires: 2029-12-03]
      F654F198B5DBB2B5CD3F1A36F8897F591D38F253
uid           [ unknown] dan <dan@example.com>
ssb   cv25519 2026-12-04 [E]
      8B4B05B7A50B915CC26168DABB06C0AFC80E0996
```

The primary key line now reads `sec#`. The `#` shows that the secret key is not on this machine. In this state you can sign and decrypt with the subkeys, but you cannot do operations that need the primary key, such as adding a new subkey or extending an expiration date.
