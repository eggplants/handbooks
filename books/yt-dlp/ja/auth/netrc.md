# `--netrc` / `-u`: ID とパスワードでログインする

サイトによっては、yt-dlp の extractor がログインの手順を実装している。そうしたサイトでは ID とパスワードを渡せば、Cookie を用意しなくてもログインできる。ブラウザーのない環境で動かすときに都合がよい。

どのサイトがこの方法に対応しているかは、extractor ごとに違う。YouTube は対応していない。ID とパスワードを渡すと、次の警告が出て、ログインしないまま処理が続く。

```text
WARNING: [youtube] Login with password is not supported for YouTube. Use --cookies-from-browser or --cookies for the authentication. See  https://github.com/yt-dlp/yt-dlp/wiki/FAQ#how-do-i-pass-cookies-to-yt-dlp  for how to manually pass cookies. Also see  https://github.com/yt-dlp/yt-dlp/wiki/Extractors#exporting-youtube-cookies  for tips on effectively exporting YouTube cookies
```

## `-u` / `-p`: コマンドラインで渡す

`-u`（`--username`）と `-p`（`--password`）で、ID とパスワードを渡す。

```console
$ yt-dlp -u alice@example.com -p 'パスワード' URL
```

`-p` を省くと、yt-dlp はパスワードを対話的に尋ねる。入力した文字は表示されない。二段階認証のコードは `-2`（`--twofactor`）で渡す。

コマンドラインに書いたパスワードは、シェルの履歴に残り、実行中はほかのユーザーからプロセスの一覧で見える。yt-dlp 自身は `-v` のログでこれらの値を伏せる。

```console
$ yt-dlp -v -u alice@example.com -p hunter2 -s 'https://www.youtube.com/watch?v=SkVqJ1SGeL0' 2>&1 | head -1
[debug] Command-line config: ['-v', '-u', 'PRIVATE', '-p', 'PRIVATE', '-s', 'https://www.youtube.com/watch?v=SkVqJ1SGeL0']
```

`-v` の出力を不具合の報告に貼っても、ID とパスワードは漏れない。伏せられるのは `-u`、`-p`、`--video-password`、`--ap-username`、`--ap-password` の値である。

## `--netrc`: ファイルに書いておく

毎回パスワードを打たずに済ませるには、`.netrc` というファイルに書いておく。`.netrc` は、FTP のクライアントなどが昔から使っている、ホストごとの ID とパスワードを書くファイルである。

```console
$ touch ~/.netrc
$ chmod 600 ~/.netrc
```

ほかのユーザーから読めないように、権限を自分だけに絞る。中身には、一行に一つのサイトを書く。

```text
machine twitch login alice password ここにパスワード
machine vimeo login alice@example.com password ここにパスワード
```

`machine` のあとに書くのは、ホスト名ではなく extractor の名前である。小文字で書く。extractor の名前は `--list-extractors` で調べられる。

`.netrc` は、`-n`（`--netrc`）を付けたときだけ読まれる。

```console
$ yt-dlp -n URL
```

設定ファイルに `--netrc` と書いておけば、対応するサイトでは自動でログインする。`.netrc` を `~` 以外の場所に置くときは、`--netrc-location` でファイルかディレクトリを指定する。

## `--netrc-cmd`: パスワードをコマンドから受け取る

`.netrc` は、パスワードを平文でディスクに置く。それを避けたいときは、`--netrc-cmd` で、パスワードを出力するコマンドを指定する。

```console
$ yt-dlp --netrc-cmd 'gpg --decrypt ~/.authinfo.gpg' URL
```

コマンドは `.netrc` と同じ形式のテキストを標準出力に書き、成功したら 0 で終わるようにする。コマンドの中の `{}` は extractor の名前に置き換わる。パスワードマネージャーのコマンドラインツールに、サイトごとの項目を問い合わせる、という使い方ができる。

## 動画ごとのパスワード

アカウントではなく、動画そのものにパスワードが掛かっていることがある。Vimeo の限定公開の動画などである。このパスワードは `--video-password` で渡す。

```console
$ yt-dlp --video-password 'パスワード' URL
```

## クライアント証明書

社内の動画配信サーバーのように、クライアント証明書を求めるサイトでは、`--client-certificate` に PEM 形式の証明書を渡す。秘密鍵が別のファイルなら `--client-certificate-key` で指定し、鍵が暗号化されていれば `--client-certificate-password` でパスワードを渡す。
