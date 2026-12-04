# `--decrypt`: read the output of decryption

Decrypting is just a matter of giving `--decrypt` the encrypted file, but the output contains information you should check.

```console
$ printf 'hello\n' > hello.txt
$ gpg --encrypt --recipient alice --recipient bob --output hello.gpg hello.txt
gpg: checking the trustdb
gpg: marginals needed: 3  completes needed: 1  trust model: pgp
gpg: depth: 0  valid:   1  signed:   1  trust: 0-, 0q, 0n, 0m, 0f, 1u
gpg: depth: 1  valid:   1  signed:   0  trust: 1-, 0q, 0n, 0m, 0f, 0u
gpg: next trustdb check due at 2029-12-03
$ gpg --decrypt hello.gpg
gpg: encrypted with cv25519 key, ID 4358F372415FEC25, created 2026-12-04
      "bob <bob@example.com>"
gpg: encrypted with cv25519 key, ID 902AFD0826DB49E3, created 2026-12-04
      "alice <alice@example.com>"
hello
```

The decrypted content goes to standard output, and the lines that start with `gpg:` go to standard error. When you pipe the output to another command, only standard output flows through.

```console
$ gpg --decrypt hello.gpg 2>/dev/null | wc -c
6
```

## Decrypting a tampered file

If an encrypted file is altered along the way, decryption fails. When it encrypts, `gpg` also attaches information for checking integrity.

```console
$ cp hello.gpg broken.gpg
$ printf '\x00' | dd of=broken.gpg bs=1 seek=$(( $(stat -c %s broken.gpg) - 5 )) conv=notrunc 2>/dev/null
$ gpg --decrypt broken.gpg; echo "exit code: $?"
gpg: encrypted with cv25519 key, ID 4358F372415FEC25, created 2026-12-04
      "bob <bob@example.com>"
gpg: encrypted with cv25519 key, ID 902AFD0826DB49E3, created 2026-12-04
      "alice <alice@example.com>"
gpg: gcry_cipher_checktag (final) failed: Checksum error
gpg: [don't know]: invalid packet (ctb=00)
gpg: WARNING: encrypted message has been manipulated!
gpg: [don't know]: invalid packet (ctb=00)
exit code: 2
```

`WARNING: encrypted message has been manipulated!` is a warning that `gpg` detected that the body was altered, and the exit code is not 0. When you write to a file with `--output`, no file is left behind if decryption fails.

```console
$ gpg --output out.txt --decrypt broken.gpg 2>/dev/null; echo "exit code: $?"
exit code: 2
$ ls out.txt
ls: cannot access 'out.txt': No such file or directory
```

**When the output goes to standard output, content that was already written cannot be taken back, even if decryption fails.** In a script, always check the exit code of `gpg`.

## Looking at the packet structure

`--list-packets` shows which method was used to encrypt the file.

```console
$ gpg --list-packets hello.gpg 2>/dev/null
# off=0 ctb=84 tag=1 hlen=2 plen=94
:pubkey enc packet: version 3, algo 18, keyid 902AFD0826DB49E3
	data: [263 bits]
	data: [392 bits]
# off=96 ctb=84 tag=1 hlen=2 plen=94
:pubkey enc packet: version 3, algo 18, keyid 4358F372415FEC25
	data: [263 bits]
	data: [392 bits]
# off=192 ctb=d4 tag=20 hlen=2 plen=81 new-ctb
:ocb encrypted packet: cipher=9 aead=2 cb=16
	length: 81
# off=213 ctb=a3 tag=8 hlen=1 plen=0 indeterminate
:compressed packet: algo=2
# off=215 ctb=ac tag=11 hlen=2 plen=21
:literal data packet:
	mode b (62), created 1796388420, name="hello.txt",
	raw data: 6 bytes
```

The `pubkey enc packet` is the wrapped key for each recipient, and the `ocb encrypted packet` is the body. You can look at the structure even if you do not have the secret key needed to decrypt.
