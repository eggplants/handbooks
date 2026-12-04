# Signing and verification

Signing uses keys in the opposite direction from encryption. Encryption locks with the other person's public key and unlocks with the other person's secret key. A signature is marked with your own secret key, and anyone can check it with your public key.

![A hash is computed from the file, a signature is made from it with the secret key, and the signature is verified with the public key](../images/sign-verify.svg)

What a signature covers is not the file's content itself but a hash (a digest) computed from it. If even one character of the content changes, the hash changes and no longer matches the signature. For this reason, verification can establish two things: that the content has not changed since it was signed, and that the owner of the signing key really signed it. A signature does not tell you whether the content is correct or whether the signer is someone you can trust.
