# `ast_tls_cert`: create certificates

Listening with TLS requires a server certificate and a private key. A phone looks at the certificate to confirm that what it connects to is the real Asterisk. Just to try TLS out, you can create your own CA (certificate authority) and issue a self-signed certificate. `contrib/scripts/ast_tls_cert` in the Asterisk source does this in one step.

## Creating a CA and a server certificate

```console
$ mkdir -p /etc/asterisk/keys
$ cd /usr/src/asterisk-24.0.0
$ contrib/scripts/ast_tls_cert -C pbx.example.com -O "Acme" -d /etc/asterisk/keys -e

No config file specified, creating '/etc/asterisk/keys/tmp.cfg'
You can use this config file to create additional certs without
re-entering the information for the fields in the certificate
Creating CA key /etc/asterisk/keys/ca.key
Creating CA certificate /etc/asterisk/keys/ca.crt
Creating certificate /etc/asterisk/keys/asterisk.key
Creating signing request /etc/asterisk/keys/asterisk.csr
Creating certificate /etc/asterisk/keys/asterisk.crt
Combining key and crt into /etc/asterisk/keys/asterisk.pem
Certificate request self-signature ok
subject=CN=pbx.example.com, O=Acme
$ ls -l /etc/asterisk/keys
total 32
-rw------- 1 root root 1472 Dec  7 12:49 asterisk.crt
-rw------- 1 root root  920 Dec  7 12:49 asterisk.csr
-rw------- 1 root root 1708 Dec  7 12:49 asterisk.key
-rw------- 1 root root 3180 Dec  7 12:49 asterisk.pem
-rw------- 1 root root  150 Dec  7 12:49 ca.cfg
-rw------- 1 root root 1805 Dec  7 12:49 ca.crt
-rw------- 1 root root 3272 Dec  7 12:49 ca.key
-rw------- 1 root root  115 Dec  7 12:49 tmp.cfg
```

| Option | Meaning |
|---|---|
| `-C` | The Common Name of the certificate. Set it to the host name (or IP address) that the phones connect to. A phone checks whether the name it connects to matches the name in the certificate |
| `-O` | The organization name. It is included as information |
| `-d` | The output directory |
| `-e` | Do not encrypt the private key of the CA. Without it, you are asked interactively for a passphrase to encrypt the key with 3DES |
| `-v` | The validity period in days. The default is 365 days |

The files created are as follows.

| File | Contents |
|---|---|
| `ca.crt`, `ca.key` | The certificate and private key of the CA. Distribute `ca.crt` to the phones so that they trust it. Do not give `ca.key` to anyone else |
| `asterisk.crt`, `asterisk.key` | The server certificate and private key of Asterisk. Used for `cert_file` and `priv_key_file` in `pjsip.conf` |
| `asterisk.pem` | `asterisk.crt` and `asterisk.key` concatenated into one file. `chan_pjsip` does not use it |
| `asterisk.csr`, `ca.cfg`, `tmp.cfg` | The signing request and the configuration files made along the way |

The certificate expires in 365 days. You can check the dates as follows.

```console
$ openssl x509 -in /etc/asterisk/keys/asterisk.crt -noout -subject -issuer -dates
subject=CN=pbx.example.com, O=Acme
issuer=CN=Asterisk Private CA, O=Acme
notBefore=Dec  7 03:49:01 2026 GMT
notAfter=Dec  7 03:49:01 2027 GMT
```

## When verification fails

Try verifying the new certificate against the CA certificate.

```console
$ openssl verify -CAfile /etc/asterisk/keys/ca.crt /etc/asterisk/keys/asterisk.crt
CN=Asterisk Private CA, O=Acme
error 79 at 1 depth lookup: invalid CA certificate
error /etc/asterisk/keys/asterisk.crt: verification failed
```

**With OpenSSL 3.5 in this build, verification of the certificate that `ast_tls_cert` created fails.** `invalid CA certificate` means that the CA certificate lacks the extension that marks it as a CA (`basicConstraints=CA:TRUE`). `ast_tls_cert` writes that setting in `[ext]` of its configuration file but does not pass it to `openssl req`. If the TLS implementation of a phone checks this extension strictly, the phone cannot connect to Asterisk. The phone used to verify this book (baresip) ran with server certificate verification disabled, so it did not hit this failure. For phones that enable verification, create the CA in the following way.

## Creating the CA with OpenSSL

Create the CA certificate with the `openssl` command and leave only the issuing of the server certificate to `ast_tls_cert`. Pass the existing CA certificate and private key with `-c` and `-k`.

```console
$ rm -f /etc/asterisk/keys/*
$ cd /etc/asterisk/keys
$ openssl req -x509 -newkey rsa:4096 -nodes -keyout ca.key -out ca.crt -days 365 -subj "/CN=Acme Private CA/O=Acme" -addext "basicConstraints=critical,CA:TRUE" -addext "keyUsage=critical,keyCertSign,cRLSign" 2>/dev/null
$ /usr/src/asterisk-24.0.0/contrib/scripts/ast_tls_cert -C pbx.example.com -O Acme -c ca.crt -k ca.key -d /etc/asterisk/keys

No config file specified, creating '/etc/asterisk/keys/tmp.cfg'
You can use this config file to create additional certs without
re-entering the information for the fields in the certificate
Creating certificate /etc/asterisk/keys/asterisk.key
Creating signing request /etc/asterisk/keys/asterisk.csr
Creating certificate /etc/asterisk/keys/asterisk.crt
Combining key and crt into /etc/asterisk/keys/asterisk.pem
Certificate request self-signature ok
subject=CN=pbx.example.com, O=Acme
$ openssl verify -verify_hostname pbx.example.com -CAfile ca.crt asterisk.crt
asterisk.crt: OK
```

This time verification passes. Distribute this `ca.crt` to the phones so that they trust it.

## Using a certificate from a public CA

With a certificate from your own CA, each phone has to import `ca.crt`, and the certificate has to be recreated every 365 days. A PBX that accepts connections from the internet is easier to operate with a certificate for its domain name issued by a public CA such as Let's Encrypt. Phones can verify it with the CA certificates that come with their OS or device. Specify the issued certificate and private key in `pjsip.conf` in the same way as the files created here.
