# GnuPG とはなにか

GnuPG（GNU Privacy Guard）は、OpenPGP という規格にもとづいて、データの暗号化と署名を行うコマンドラインツールである。単に GPG と呼ばれることも多い。Werner Koch が 1997 年に作りはじめ、現在は g10 Code GmbH を中心に開発されている。実装は C で、公式の開発は [gnupg.org](https://gnupg.org/) にあり、[github.com/gpg/gnupg](https://github.com/gpg/gnupg) にも同じ内容が置かれている。ライセンスは GPL-3.0-or-later である。

名前が指すものは `gpg` というコマンドだけではない。GnuPG は、複数のプログラムが連携する小さなシステムで、`gpgconf --list-components` で一覧できる。

```console
$ gpgconf --list-components
gpg:OpenPGP:/usr/local/bin/gpg
gpgsm:S/MIME:/usr/local/bin/gpgsm
keyboxd:Public Keys:/usr/local/libexec/keyboxd
gpg-agent:Private Keys:/usr/local/bin/gpg-agent
scdaemon:Smartcards:/usr/local/libexec/scdaemon
dirmngr:Network:/usr/local/bin/dirmngr
pinentry:Passphrase Entry:/usr/local/bin/pinentry
```

![gpg を中心に、公開鍵を持つ keyboxd、秘密鍵を持つ gpg-agent、ネットワークの dirmngr、スマートカードの scdaemon、パスフレーズ入力の pinentry が並ぶ図](../images/components.svg)

利用者が普段打つのは `gpg` である。`gpg` 自身は鍵を保存しない。公開鍵は `keyboxd` が、秘密鍵は `gpg-agent` が預かる。鍵サーバーや Web Key Directory への問い合わせは `dirmngr` が、スマートカードの操作は `scdaemon` が受け持つ。パスフレーズを尋ねる画面は `pinentry` という別のプログラムである。これらのデーモンは、必要になったときに `gpg` が自動で起動するので、利用者が起動を意識することはほとんどない。詳しくは[「`gpg-agent` と pinentry」](../agent/README.md)で説明する。

`gpg` のほかに、S/MIME（X.509 証明書）を扱う `gpgsm` と、署名の検証だけを行う小さな `gpgv` が付属する。本書は日常の大半を占める OpenPGP の `gpg` を中心に扱う。
