# `gpgconf` と `gpg-connect-agent`: デーモンを操作する

`gpg` を使っているだけでは裏で動いているデーモンの存在を意識しない。設定を変えたあとに反映したい、動かなくなったデーモンを止めたい、鍵の置き場所を知りたい、といった場面で、`gpgconf` と `gpg-connect-agent` を使う。

## `gpgconf --list-dirs`: ファイルと socket の場所を知る

```console
$ gpgconf --list-dirs
sysconfdir:/usr/local/etc/gnupg
bindir:/usr/local/bin
libexecdir:/usr/local/libexec
libdir:/usr/local/lib/gnupg
datadir:/usr/local/share/gnupg
localedir:/usr/local/share/locale
socketdir:/home/alice/.gnupg
dirmngr-socket:/home/alice/.gnupg/S.dirmngr
keyboxd-socket:/home/alice/.gnupg/S.keyboxd
agent-ssh-socket:/home/alice/.gnupg/S.gpg-agent.ssh
agent-extra-socket:/home/alice/.gnupg/S.gpg-agent.extra
agent-browser-socket:/home/alice/.gnupg/S.gpg-agent.browser
agent-socket:/home/alice/.gnupg/S.gpg-agent
homedir:/home/alice/.gnupg
```

`homedir` が設定とデータを置くホームディレクトリで、`agent-socket` などの `socket` がデーモンとの通信に使う Unix ドメインソケットである。`gpgconf --list-dirs homedir` のように、項目を一つだけ指定すると、値だけが出る。

```console
$ gpgconf --list-dirs homedir
/home/alice/.gnupg
```

## `gpgconf --kill` / `--launch` / `--reload`: デーモンを操作する

| コマンド | 動作 |
|---|---|
| `gpgconf --kill gpg-agent` | `gpg-agent` を終了させる |
| `gpgconf --launch gpg-agent` | `gpg-agent` が動いていなければ起動する |
| `gpgconf --reload gpg-agent` | 設定ファイルを読み直させる。覚えられたパスフレーズも消える |
| `gpgconf --kill all` | すべてのデーモンを終了させる |

`gpg-agent.conf` を書き換えたあとは、`--reload` で足りることが多い。`enable-ssh-support` のように、起動時にだけ読まれる設定は、一度 `--kill` して、次の使用で再起動させる必要がある。

```console
$ pgrep -a gpg-agent
17876 gpg-agent --homedir /home/alice/.gnupg --daemon
$ gpgconf --kill gpg-agent
$ pgrep -a gpg-agent; echo "終了コード: $?"
終了コード: 1
$ gpgconf --launch gpg-agent
$ pgrep -a gpg-agent
17888 gpg-agent --homedir /home/alice/.gnupg --daemon
```

## `gpgconf --list-options`: 設定できる項目を知る

```console
$ gpgconf --list-options gpg-agent | cut -d: -f1 | head -12
Monitor
verbose
quiet
debug-level
log-file
Configuration
disable-scdaemon
enable-ssh-support
ssh-fingerprint-digest
enable-putty-support
faked-system-time
Security
```

コンポーネントごとに、設定できる項目を一覧できる。出力の最初の欄が項目名である。

## `gpg-connect-agent`: `gpg-agent` と直接話す

`gpg-connect-agent` は、`gpg-agent` に命令を送って、応答を読む道具である。命令を引数に渡して、最後に `/bye` で終わる。

```console
$ gpg-connect-agent 'getinfo version' /bye
D 2.5.24
OK
$ gpg-connect-agent 'keyinfo --list' /bye
S KEYINFO 3798508E77B7D8C271611279B525E9F9EAADE24E D - - - C - - -
S KEYINFO 10132C926DE5ACD087831BE8A378803ED132EA67 D - - - C - - -
OK
```

`OK` で終わる応答は、命令が成功したことを示す。`gpg-agent` が動いていなければ、`gpg-connect-agent` は、自分で起動する。

```console
$ gpg-connect-agent 'help' /bye | head -8
# NOP
# CANCEL
# OPTION
# BYE
# AUTH
# RESET
# END
# HELP
```
