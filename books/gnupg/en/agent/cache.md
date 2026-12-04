# How long a passphrase is remembered

Once you have typed a passphrase, you want to be able to sign for a while without typing it again. On the other hand, you do not want someone else to be able to sign while you are away from your seat. `gpg-agent` controls how long it remembers a passphrase with two settings.

Create a key with a passphrase, and check whether `gpg-agent` remembers it.

```console
$ gpg --batch --pinentry-mode loopback --passphrase 'secret' --quick-gen-key 'dan <dan@example.com>'
gpg: directory '/home/alice/.gnupg' created
gpg: /home/alice/.gnupg/trustdb.gpg: trustdb created
gpg: directory '/home/alice/.gnupg/openpgp-revocs.d' created
gpg: revocation certificate stored as '/home/alice/.gnupg/openpgp-revocs.d/16CBF736CA08B506CBCC6828498CACF20A056D16.rev'
$ gpg-connect-agent 'keyinfo --list' /bye
S KEYINFO BC765FD6550461F605E84B4B8583DCB71A1CC478 D - - - P - - -
S KEYINFO C95B8E8D54C2A725CEE962EB4FEEEB1E4456BC59 D - - - P - - -
OK
```

`gpg-connect-agent` printed the list of keys that `gpg-agent` manages. Each line starts with the keygrip of a key, and `P` shows that the key is protected by a passphrase. The passphrase is not remembered yet. Sign something, then look again.

```console
$ echo hello > hello.txt
$ gpg --batch --pinentry-mode loopback --passphrase 'secret' --sign --output hello.sig hello.txt
$ gpg-connect-agent 'keyinfo --list' /bye
S KEYINFO BC765FD6550461F605E84B4B8583DCB71A1CC478 D - - 1 P - - -
S KEYINFO C95B8E8D54C2A725CEE962EB4FEEEB1E4456BC59 D - - - P - - -
OK
```

One of the two lines, the one for the key that made the signature, now has `1` in the field before `P`. The passphrase is being remembered.

## Setting how long it is remembered

The time is determined by `default-cache-ttl` and `max-cache-ttl` in `gpg-agent.conf`.

| Option | Default | Meaning |
|---|---|---|
| `default-cache-ttl` | 600 seconds | How long the passphrase is remembered after its last use. It is extended each time it is used |
| `max-cache-ttl` | 7200 seconds | The maximum time the passphrase is remembered after it was first entered. It is not extended by continued use |
| `default-cache-ttl-ssh` | 1800 seconds | `default-cache-ttl` for SSH keys |
| `max-cache-ttl-ssh` | 7200 seconds | `max-cache-ttl` for SSH keys |

Set the remembering time to 1 second and try it. After writing the configuration file, make `gpg-agent` reread it.

```console
$ echo 'default-cache-ttl 1' >> ~/.gnupg/gpg-agent.conf
$ gpgconf --reload gpg-agent
$ gpg --batch --pinentry-mode loopback --passphrase 'secret' --sign --output hello2.sig hello.txt
$ sleep 3
$ gpg-connect-agent 'keyinfo --list' /bye
S KEYINFO BC765FD6550461F605E84B4B8583DCB71A1CC478 D - - - P - - -
S KEYINFO C95B8E8D54C2A725CEE962EB4FEEEB1E4456BC59 D - - - P - - -
OK
```

After signing and waiting 3 seconds with `sleep 3`, the field before `P` went back to `-`. The next time you sign, you are asked for the passphrase again.

## Making it forget a remembered passphrase right now

When you want it to forget the passphrase at once, for example before leaving your seat, run `gpgconf --reload gpg-agent`. The remembered passphrase is cleared.

```console
$ gpg --batch --pinentry-mode loopback --passphrase 'secret' --sign --output hello3.sig hello.txt
$ gpg-connect-agent 'keyinfo --list' /bye
S KEYINFO BC765FD6550461F605E84B4B8583DCB71A1CC478 D - - 1 P - - -
S KEYINFO C95B8E8D54C2A725CEE962EB4FEEEB1E4456BC59 D - - - P - - -
OK
$ gpgconf --reload gpg-agent
$ gpg-connect-agent 'keyinfo --list' /bye
S KEYINFO BC765FD6550461F605E84B4B8583DCB71A1CC478 D - - - P - - -
S KEYINFO C95B8E8D54C2A725CEE962EB4FEEEB1E4456BC59 D - - - P - - -
OK
```

Stopping `gpg-agent` with `gpgconf --kill gpg-agent` also clears the remembered passphrase.
