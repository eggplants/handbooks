# Basic usage

Three operations cover everyday GnuPG use: creating a key, sending an encrypted file, and sending a signed file. All three rest on one mechanism, the key pair.

A key pair consists of a public key and a secret key. You can give your public key to anyone, while the secret key stays with you alone. The two are mathematically paired, and what one locks, the other unlocks.

![A box locked with Bob's public key can be opened only with Bob's secret key, and a signature made with Alice's secret key can be checked with Alice's public key.](../images/public-private.svg)

To encrypt, you lock the data with the recipient's public key, and only that person's secret key can unlock it. To sign, the author marks the data with their own secret key, and anyone can check that mark with the author's public key. Because encrypting and signing use the keys in opposite directions, it helps to remember this rule: use the other person's public key to encrypt, and your own secret key to sign.
