# 終了ステータス

コマンドは終わるときに 0 から 255 の整数を一つ返す。シェルでは `$?` で読める。0 は成功、それ以外は失敗で、数の意味はコマンドごとに決まっている。`&&`、`||`、`if` はこの値で分岐する。

```console
$ ls /nosuch; echo $?
ls: cannot access '/nosuch': No such file or directory
2
$ cat /nosuch; echo $?
cat: /nosuch: No such file or directory
1
$ test -f /nosuch; echo $?
1
$ test; echo $?
1
$ sort --foo 2>/dev/null; echo $?
2
```

`ls` はファイルが見つからないと 2、`cat` は 1 を返す。`test` は条件が偽なら 1 を返す。引数なしの `test` は偽である。`sort` はオプションが誤っていると 2 を返す。

## 失敗の種類を分けるコマンド

結果を 0 と 1 で表すだけでなく、失敗の理由を数で書き分けるコマンドがある。

| コマンド | 終了ステータス |
|---|---|
| `timeout` | 時間切れで 124、`timeout` 自身の失敗で 125、コマンドが実行できないと 126、見つからないと 127 |
| `env`、`nohup`、`nice`、`stdbuf`、`chroot` | コマンドが見つかるが実行できなければ 126、見つからなければ 127 |
| `expr` | 結果が空か 0 なら 1、式が不正なら 2 |

```console
$ timeout 1 sleep 5; echo $?
124
$ timeout 1 nosuchcmd; echo $?
timeout: failed to run command ‘nosuchcmd’: No such file or directory
127
$ env nosuchcmd 2>/dev/null; echo $?
127
$ expr 1 - 1; echo $?
0
1
$ expr 1 +; echo $?
expr: syntax error: missing argument after ‘+’
2
```

時間切れの 124 は、コマンド自身が返す 0 や 1 と見分けられる。

## `&&` / `||`: 終了ステータスで分岐する

```console
$ test -d /tmp && echo "there is /tmp"
there is /tmp
$ test -d /nosuch || echo "no /nosuch"
no /nosuch
$ mkdir out && cd out && pwd
/home/alice/work/out
```

## uutils では

終了ステータスは GNU と同じ値になる。出力のメッセージは違っても、スクリプトが読むのは数値のほうである。

```console
$ ls /nosuch; echo $?
ls: cannot access '/nosuch': No such file or directory
2
$ cat /nosuch; echo $?
cat: /nosuch: No such file or directory
1
$ timeout 1 sleep 5; echo $?
124
$ expr 1 +; echo $?
expr: syntax error: missing argument after '+'
2
```
