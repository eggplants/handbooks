# `head` / `tail`: 先頭と末尾を出す

```console
$ head -n 2 access.log
192.0.2.10 - - [03/Nov/2026:09:15:01 +0000] "GET /index.html HTTP/1.1" 200 5120
192.0.2.11 - - [03/Nov/2026:09:15:07 +0000] "GET /about.html HTTP/1.1" 200 2048
$ head -n -10 access.log
192.0.2.10 - - [03/Nov/2026:09:15:01 +0000] "GET /index.html HTTP/1.1" 200 5120
192.0.2.11 - - [03/Nov/2026:09:15:07 +0000] "GET /about.html HTTP/1.1" 200 2048
$ tail -n 2 access.log
192.0.2.10 - - [03/Nov/2026:09:24:50 +0000] "GET /css/site.css HTTP/1.1" 304 0
192.0.2.11 - - [03/Nov/2026:09:25:27 +0000] "GET /missing.html HTTP/1.1" 404 196
$ tail -n +11 access.log
192.0.2.10 - - [03/Nov/2026:09:24:50 +0000] "GET /css/site.css HTTP/1.1" 304 0
192.0.2.11 - - [03/Nov/2026:09:25:27 +0000] "GET /missing.html HTTP/1.1" 404 196
$ head -c 20 access.log; echo
192.0.2.10 - - [03/N
$ tail -c 12 access.log
.1" 404 196
```

`-n NUM` は行、`-c NUM` はバイトで数える。`head` に負の数（`-n -10`）を渡すと、「末尾の 10 行を除いて出す」の意味になる。`tail` に `+NUM` を渡すと、「NUM 行目から最後まで」の意味になる。

## 複数のファイル

```console
$ head -n 1 a.txt b.txt
==> a.txt <==
1

==> b.txt <==
x
$ head -q -n 1 a.txt b.txt
1
x
$ tail -n 1 -v a.txt
==> a.txt <==
3
```

複数のファイルを渡すと、`==> a.txt <==` という見出しが付く。`-q` で消し、`-v` は 1 つのときにも付ける。

## `tail -f`: 増える末尾を追いかける

ログを監視するときは、`tail -f` を使う。ファイルの末尾を出したあと、追記されるのを待ち続ける。`-F` は `--follow=name --retry` と同じで、ファイルが置き換えられても名前で追いかけ直す。ログのローテーションの後でも切れない。

```console
$ : > live.log; (sleep 0.3; echo 'added' >> live.log) & timeout 1 tail -n 0 -f live.log; echo $?
added
124
```

上の例では、0.3 秒後に別のプロセスが 1 行を追記し、`timeout` が 1 秒後に `tail` を止めている（終了ステータス 124）。

`--pid=PID` を付けると、指定したプロセスが終わったときに `tail` も終わる。シェルスクリプトで、ほかのコマンドの出力が終わるまで追うときに使う。

## uutils では

ここに挙げた例は uutils でも GNU と同じ出力になる。

```console
$ head -n -10 access.log
192.0.2.10 - - [03/Nov/2026:09:15:01 +0000] "GET /index.html HTTP/1.1" 200 5120
192.0.2.11 - - [03/Nov/2026:09:15:07 +0000] "GET /about.html HTTP/1.1" 200 2048
$ tail -n +11 access.log
192.0.2.10 - - [03/Nov/2026:09:24:50 +0000] "GET /css/site.css HTTP/1.1" 304 0
192.0.2.11 - - [03/Nov/2026:09:25:27 +0000] "GET /missing.html HTTP/1.1" 404 196
$ head -n 1 a.txt b.txt
==> a.txt <==
1

==> b.txt <==
x
$ tail -c 12 access.log
.1" 404 196
```
