# Managing keys

A key you create with `--quick-gen-key` looks like a single thing, but it is made of several parts. Once you know the parts, you can tell which part an operation acts on when you extend an expiration date, add an email address or revoke a key.

![A primary key with a user ID, a signing subkey, an encryption subkey and an authentication subkey attached to it](../images/key-structure.svg)

At the center is the primary key, which defines the identity of the key. What sets it apart is that it can sign other keys and subkeys, and its fingerprint is the name of the whole key. One or more user IDs, each pairing a name with an email address, are bound to the primary key. For everyday signing and encryption you use subkeys rather than the primary key. You can create a subkey for each purpose: signing (`S`), encryption (`E`) or authentication (`A`).

The advantage of this split is that you can keep the primary key away from the place where you work every day. If a subkey leaks while the primary key is safe, you can revoke that subkey and replace it with a new one, and the identity of the key is preserved.
