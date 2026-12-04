# Encryption and decryption

A file made by `gpg --encrypt` contains two parts: the encrypted body, and a part that wraps the key needed to read it. Once you know this two-layer structure, you can see why the file does not become several times larger when you add recipients.

![The body is encrypted with a random symmetric key, and that key is wrapped with each recipient's public key and bundled into the file](../images/encrypt-flow.svg)

Public-key cryptography is too slow to encrypt a long body directly. So each time it encrypts, `gpg` first creates a random symmetric key (the session key) and encrypts the body with it. Next, it encrypts the session key with the recipient's public key and attaches the result next to the body. What grows with each added recipient is only the small part that wraps the session key. The person who receives the file uses their own secret key to recover the session key and decrypts the body.

Thanks to this structure, the body is encrypted only once even when there are several recipients. You can also encrypt with a passphrase alone, without a public key (`--symmetric`).
