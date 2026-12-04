# Checking a key by its fingerprint

How can you confirm that a public key that arrived by email really belongs to Bob? The sender of an email can be forged, and a web page that hosts a key can be altered. So you use the fingerprint, which identifies the key itself the way a person's fingerprint identifies the person.

The fingerprint is a 40-digit hexadecimal number computed from the content of the key, and if the key differs by even one character, the value is different. You display it with `--fingerprint`.

```console
$ gpg --fingerprint bob
gpg: checking the trustdb
gpg: marginals needed: 3  completes needed: 1  trust model: pgp
gpg: depth: 0  valid:   1  signed:   0  trust: 0-, 0q, 0n, 0m, 0f, 1u
gpg: next trustdb check due at 2029-12-03
pub   ed25519 2026-12-04 [SC] [expires: 2029-12-03]
      0774 F30D 5E03 358C 58E3  EB6D 25FF 3E7E 3D09 54E6
uid           [ unknown] bob <bob@example.com>
sub   cv25519 2026-12-04 [E]
      0053 5C4E 7241 D3B6 CD24  363A 4358 F372 415F EC25
```

The groups of four digits make it easier to read the value aloud and to compare it by eye. Compare the value you have with the one you received from Bob through **another channel**. You can have him read it out in person, ask him over the phone, or compare it with what is printed on a business card or written in a separate signed email.

There is no point in comparing a public key received by email with a fingerprint written in the same email. Someone who can alter the email will alter both.

## Checking the key in a file without importing it

To see the fingerprint of the key in a file before importing it, add `--fingerprint` to `--show-keys`.

```console
$ GNUPGHOME=$HOME/bobhome gpg --armor --export bob@example.com > bob.pub.asc
$ gpg --show-keys --fingerprint bob.pub.asc
pub   ed25519 2026-12-04 [SC] [expires: 2029-12-03]
      0774 F30D 5E03 358C 58E3  EB6D 25FF 3E7E 3D09 54E6
uid                      bob <bob@example.com>
sub   cv25519 2026-12-04 [E]
      0053 5C4E 7241 D3B6 CD24  363A 4358 F372 415F EC25
```

The fingerprint has the same value whether the key is already in your keyring or is still in a file.

## Do not use shortened key IDs for comparison

Avoid comparing by key ID, that is, by only the last 8 or 16 hexadecimal digits. A short ID allows someone to create a different key with the same value. Use all 40 digits for the comparison.
