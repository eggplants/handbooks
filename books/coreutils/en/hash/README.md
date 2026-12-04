# Hashing and encoding

Is the downloaded file intact? Do two files have the same contents? How do you send a binary through a channel that carries only text? Hashes (digests) answer the first two questions, and encodings answer the last. Both map a sequence of bytes into another form. A hash is a one-way mapping that cannot be reversed, and an encoding is a mapping that can be reversed.

![A hash is one-way, and an encoding round-trips](../images/hash-vs-encode.svg)
