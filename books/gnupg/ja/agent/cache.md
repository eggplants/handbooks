# パスフレーズが覚えられる時間

パスフレーズを一度入力したら、しばらく入力せずに署名できてほしい。一方で、席を離れたあいだに誰かが署名できてしまうのも困る。`gpg-agent` は、パスフレーズを覚えておく時間を、二つの設定で決めている。

パスフレーズを付けた鍵を作り、`gpg-agent` が覚えているかを確かめる。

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

`gpg-connect-agent` で、`gpg-agent` が管理する鍵の一覧を見た。各行は鍵のキーグリップで始まり、`P` は、その鍵がパスフレーズで保護されていることを示す。まだパスフレーズは覚えられていない。署名してから、もう一度見る。

```console
$ echo hello > hello.txt
$ gpg --batch --pinentry-mode loopback --passphrase 'secret' --sign --output hello.sig hello.txt
$ gpg-connect-agent 'keyinfo --list' /bye
S KEYINFO BC765FD6550461F605E84B4B8583DCB71A1CC478 D - - 1 P - - -
S KEYINFO C95B8E8D54C2A725CEE962EB4FEEEB1E4456BC59 D - - - P - - -
OK
```

署名した鍵（2 行のうち、署名に使った鍵）の行で、`P` の前の欄が `1` になった。パスフレーズが覚えられている。

## 覚えておく時間を決める

時間は `gpg-agent.conf` の `default-cache-ttl` と `max-cache-ttl` で決まる。

| オプション | 設定しないとき | 内容 |
|---|---|---|
| `default-cache-ttl` | 600 秒 | 最後に使ってから、パスフレーズを覚えておく時間。使うたびに延びる |
| `max-cache-ttl` | 7200 秒 | 最初に入力してから、パスフレーズを覚えておく最大の時間。使い続けても延びない |
| `default-cache-ttl-ssh` | 1800 秒 | SSH の鍵に対する `default-cache-ttl` |
| `max-cache-ttl-ssh` | 7200 秒 | SSH の鍵に対する `max-cache-ttl` |

覚えておく時間を 1 秒にして、試してみる。設定ファイルを書いたら、`gpg-agent` に読み直させる。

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

署名してから `sleep 3` で 3 秒待つと、`P` の前の欄が `-` に戻った。次に署名するときは、またパスフレーズを尋ねられる。

## 覚えたパスフレーズを今すぐ忘れさせる

席を離れる前などに、すぐ忘れさせたいときは、`gpgconf --reload gpg-agent` を実行する。覚えられていたパスフレーズが消える。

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

`gpgconf --kill gpg-agent` で `gpg-agent` を終了させても、覚えられていたパスフレーズは消える。
