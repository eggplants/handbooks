# `--symmetric`: encrypt with a passphrase alone

When you do not have the other person's public key, or the other person has no `gpg` key, you can encrypt with a passphrase alone. This suits backups for yourself, and handing files to someone to whom you can pass the passphrase by another route.

```console
$ printf 'Keep this secret\n' > memo.txt
$ gpg --batch --pinentry-mode loopback --passphrase 'correct horse' --symmetric --output memo.gpg memo.txt
$ gpg --list-packets memo.gpg 2>/dev/null | head -4
# off=0 ctb=8c tag=3 hlen=2 plen=13
:symkey enc packet: version 4, cipher 9, aead 0, s2k 3, hash 8
	salt BF629D5E1D6ED4CF, count 65011712 (255)
# off=15 ctb=d2 tag=18 hlen=2 plen=78 new-ctb
```

`--symmetric` (`-c`) derives a symmetric key from the passphrase and encrypts with it. Instead of typing the passphrase on screen, the example passes it with `--passphrase`. **A passphrase written on the command line with `--passphrase` is visible to other users on the same machine, for example in the output of `ps`.** Outside of experiments, type it in the pinentry prompt, or pass it from a file or from standard input with `--passphrase-file` or `--passphrase-fd`.

You decrypt with the ordinary `--decrypt`.

```console
$ gpg --batch --pinentry-mode loopback --passphrase 'correct horse' --decrypt memo.gpg
gpg: AES256.CFB encrypted data
gpg: encrypted with 1 passphrase
Keep this secret
$ gpg --batch --pinentry-mode loopback --passphrase 'wrong' --decrypt memo.gpg; echo "exit code: $?"
gpg: AES256.CFB encrypted data
gpg: encrypted with 1 passphrase
gpg: decryption failed: Bad session key
exit code: 2
```

If the passphrase is wrong, decryption fails.

## Choosing the cipher

The symmetric cipher is AES-256 by default. You can change it with `--cipher-algo`. The ciphers you can use are listed on the `Cipher:` line of `gpg --version`.

```console
$ gpg --version | sed -n '/^Cipher/,/^Hash/p'
Cipher: IDEA, 3DES, CAST5, BLOWFISH, AES, AES192, AES256, TWOFISH,
        CAMELLIA128, CAMELLIA192, CAMELLIA256
Hash: SHA1, RIPEMD160, SHA256, SHA384, SHA512, SHA224
```

**The strength of a file encrypted with a passphrase is the strength of the passphrase.** Unlike public-key encryption, anyone who obtains the file can try to guess the passphrase as many times as they like. Avoid short words and words found in a dictionary.
