# Keeping a key on a smartcard

Instead of carrying a secret key around as a file, you can keep it on an OpenPGP smartcard such as a YubiKey or a Nitrokey. A secret key stored on the card cannot be taken out, so it cannot be copied as a file. `scdaemon` is what asks the card to sign or decrypt, and `gpg` uses it through `gpg-agent`.

The environment used for this book has neither a card nor a reader, so these operations were not tried. This page shows only the flow of the operations and the commands.

```console
$ gpg --card-status
$ gpg --edit-card
```

`gpg --card-status` prints information about the inserted card (manufacturer, serial number and key fingerprints). `--edit-card` is an interactive operation that changes the card's settings. You change the PIN and generate keys here. There is also a card-specific command, `gpg-card`.

To move a key to the card, select a subkey in the key editing screen and run `keytocard`.

```console
$ gpg --edit-key alice@example.com
gpg> key 1
gpg> keytocard
gpg> save
```

`keytocard` moves the secret key to the card, and when you save with `save`, the secret key in your keyring is replaced by a stub that shows that the key is on the card. **A key moved to the card cannot be taken out of the card.** Back up the secret key before you move it.

You can use a key on the card just like an ordinary key, with `gpg --sign` or `gpg --decrypt`. You are asked for the card's PIN for each operation.
