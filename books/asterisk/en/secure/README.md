# Certificates and encryption

By default, SIP phones encrypt nothing. The SIP messages written to the Asterisk log (you can see them with `pjsip set logger on`) were plain text in which anyone could read who called whom. If the RTP that carries the audio is not encrypted either, someone on the same network can extract it and listen.

![Two paths between a phone and Asterisk. The upper one protects SIP with TLS, and the lower one protects the audio with SRTP](../images/secure-layers.svg)

There are two things to protect, and each has its own method. SIP messages (the signaling) are wrapped in TLS, and the audio is encrypted with SRTP. The two are independent, and you can use just one of them. However, the phone and Asterisk exchange the SRTP keys inside SIP messages (a method called SDES). Without TLS around them, the keys travel in plain text and SRTP loses its point.

To use TLS, Asterisk must hold a certificate and a private key that show its identity, and the phone must be able to verify them. The meaning of `endpoint`, `aor`, and `auth` in `pjsip.conf` is in [Endpoints, AORs, and auths: the three sections that describe an extension](../pjsip/objects.md) in the previous chapter.
