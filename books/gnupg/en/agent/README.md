# `gpg-agent` and pinentry

Suppose you run several operations in a row that use a secret key with `gpg`. The first signature asks for the passphrase, but from the second on it does not. This is because the program that holds the secret key and the passphrase is not `gpg` but a separate program, `gpg-agent`.

![gpg asks gpg-agent to sign or decrypt, and gpg-agent asks for the passphrase through pinentry only when it needs to](../images/agent-flow.svg)

When `gpg` signs or decrypts, the secret key itself never reaches `gpg`. `gpg` hands the data it wants to operate on to `gpg-agent` and receives only the result. When the passphrase of a key is needed, `gpg-agent` starts a separate program, `pinentry`, to ask the user. Once a passphrase has been entered, `gpg-agent` remembers it for a certain time, which is why you can keep using the key without being asked again.

`gpg` starts `gpg-agent` automatically the first time it is needed.
