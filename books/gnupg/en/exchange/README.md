# Key exchange and trust

Before you can send an encrypted file, you need the recipient's public key. If you import a public key that arrived by email, you can encrypt right away. But importing alone does not tell you whether the key really belongs to the other person. If the key was swapped on the way, the encrypted file can be read only by whoever swapped it.

![The steps from importing a public key, to comparing its fingerprint through another channel, to signing it and adding it to the chain of trust](../images/trust-flow.svg)

So the exchange of keys is divided into three stages. First, you receive the public key and import it into your keyring. Next, you confirm that the key belongs to the other person by comparing fingerprints over a channel other than email, such as reading them out in person or telling them over the phone. Once you have confirmed it, you sign the other person's key with your own key to record that you checked it. Signatures are also used when judging other people's keys, and the chain of trust grows.
