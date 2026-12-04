# SSH とスマートカード

SSH の秘密鍵は、ファイルとして `~/.ssh/` に置くのが一般的だが、ファイルは、コピーされても気づかない。GnuPG の `gpg-agent` は SSH エージェントの代わりを務められるので、SSH の認証に、GnuPG の鍵を使える。鍵の実体は `gpg-agent` が預かるため、パスフレーズの管理も `gpg` の鍵と同じ仕組みでそろう。

![ssh が SSH_AUTH_SOCK の socket 経由で gpg-agent に署名を頼み、gpg-agent が鍵で署名する図](../images/ssh-agent.svg)

`ssh` は、認証のときに、環境変数 `SSH_AUTH_SOCK` の socket に署名を頼む。この socket を、通常の `ssh-agent` ではなく `gpg-agent` のものに向ければ、`ssh` は何も変えずに GnuPG の鍵で認証できる。鍵がスマートカードにあるときも、同じ流れで `scdaemon` を経由して署名される。
