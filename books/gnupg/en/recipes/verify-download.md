# Verify the signature of a download

You want to check that a source tarball you downloaded really comes from its distributor. Many projects publish a `.sig` or `.asc` file, a signature for the tarball, alongside it, and you can verify it with `gpg`. In this walk-through, Alice is the distributor and Bob is the person who downloaded the files.

Alice creates the release files, signs them and publishes them.

```console
$ mkdir -p release && cd release
$ echo 'acme source' > acme-1.0.tar.gz
$ sha256sum acme-1.0.tar.gz > SHA256SUMS
$ gpg --armor --detach-sign acme-1.0.tar.gz
$ gpg --clearsign SHA256SUMS
$ ls
SHA256SUMS
SHA256SUMS.asc
acme-1.0.tar.gz
acme-1.0.tar.gz.asc
```

On Bob's side, he imports the public key and verifies the signature. He checks the fingerprint of the public key in a place separate from the release files, such as the distributor's web page. The example starts from the state where Bob has already signed Alice's public key.

```console
$ export GNUPGHOME=$HOME/bobhome
$ gpg --verify acme-1.0.tar.gz.asc acme-1.0.tar.gz
gpg: Signature made Fri Dec  4 12:47:08 2026 UTC
gpg:                using EDDSA key 2FD338D8F81B116C9016F77A24588DEDE66E3739
gpg: Good signature from "alice <alice@example.com>" [full]
```

`Good signature` and `[full]` appeared. You can also give only the signature file and have the data file inferred from the file name extension.

```console
$ gpg --verify acme-1.0.tar.gz.asc
gpg: assuming signed data in 'acme-1.0.tar.gz'
gpg: Signature made Fri Dec  4 12:47:08 2026 UTC
gpg:                using EDDSA key 2FD338D8F81B116C9016F77A24588DEDE66E3739
gpg: Good signature from "alice <alice@example.com>" [full]
```

## Verifying the signature on checksums

When the release files are large or there are several of them, another common method is to sign the checksum list (`SHA256SUMS`) instead of signing each file. First verify the signature on the list, and then check that the files match the checksums.

```console
$ gpg --verify SHA256SUMS.asc
gpg: Signature made Fri Dec  4 12:47:08 2026 UTC
gpg:                using EDDSA key 2FD338D8F81B116C9016F77A24588DEDE66E3739
gpg: Good signature from "alice <alice@example.com>" [full]
gpg: WARNING: not a detached signature; file 'SHA256SUMS' was NOT verified!
$ gpg --decrypt SHA256SUMS.asc 2>/dev/null | sha256sum --check
acme-1.0.tar.gz: OK
```

The warning at the end of the first command appears because there is a `SHA256SUMS` next to the signature ([`--sign` / `--clearsign` / `--detach-sign`: choose a signature format](../sign/sign.md) explained this). The signature verification succeeded. The second command passes the text with the signature removed to `sha256sum --check` to check that the files match the checksums.

**Only when you do both, verifying the signature and comparing the checksums, have you checked the release files.** With checksums alone, you cannot notice that the list and the files were altered together in the same place. With the signature alone, you cannot tell whether a file matches what was signed unless you have the list.

## When you do not have the public key

If you have not imported the distributor's public key, you see `Can't check signature: No public key`. You may be able to fetch the key from a keyserver or WKD, but importing it alone does not guarantee that the key belongs to the distributor. Compare its fingerprint through another channel before you use it. [Checking a key by its fingerprint](../exchange/fingerprint.md) explained how to compare.
