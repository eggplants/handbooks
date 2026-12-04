# coreutils とはなにか

`cat` と打つとき、シェルはどこかにある `cat` という実行ファイルを探して起動している。その実行ファイルがシェルごとに、ディストリビューションごとに違う中身であるとは、普通は意識しない。

GNU Core Utilities は、ファイルとシェルとテキストを扱う基本コマンドを一つにまとめた GNU プロジェクトのパッケージである。2002 年 9 月 1 日に、それまで別々だった fileutils（`ls`、`cp`、`chmod` など）、textutils（`sort`、`cut`、`tr` など）、sh-utils（`date`、`test`、`env` など）の三つが統合されて、この名前になった。この経緯はパッケージ内の `README-package-renamed-to-coreutils` に書かれている。

![三つのパッケージが一つになり、gnulib を併用し、uutils は別に再実装されたもの](../images/lineage.svg)

開発は Savannah の <https://savannah.gnu.org/git/?group=coreutils> で行われ、GitHub の <https://github.com/coreutils/coreutils> にミラーがある。実装言語は C で、ライセンスは GPLv3 以降である。9.12 の `README` はパッケージから作れるプログラムを 109 個挙げている。

## 既定のビルドで入らないコマンド

109 個のすべてが `./configure && make install` で入るわけではない。

```console
$ ls /usr/local/bin | grep -vx coreutils | wc -l
102
$ ls /usr/local/bin/arch /usr/local/bin/hostname /usr/local/bin/kill /usr/local/bin/uptime
ls: cannot access '/usr/local/bin/arch': No such file or directory
ls: cannot access '/usr/local/bin/hostname': No such file or directory
ls: cannot access '/usr/local/bin/kill': No such file or directory
ls: cannot access '/usr/local/bin/uptime': No such file or directory
```

`arch`、`coreutils`、`hostname`、`kill`、`uptime` の五つは、既定では作られも入りもしない。ソースの `build-aux/gen-lists-of-programs.sh` が `disabled_by_default_progs` として挙げているものである。入れたいときは、`./configure --enable-install-program=arch,hostname,kill,uptime` のように指定する。このほか、SELinux に対応していない環境では `chcon` と `runcon` も入らない。109 個から、入らない七つを引いた 102 個が、上で数えた数である。`grep -vx coreutils` で除いた `/usr/local/bin/coreutils` は、GNU が入れたものではなく、本書の環境に置いてある uutils の実行ファイルである（この章の最後で触れる）。本書の GNU の例もこの既定のビルドで動かしている。

## gnulib: 共有される移植性のコード

coreutils のソースには `lib/` と `gl/` という、coreutils 本体と別の出自を持つ部分がある。<https://github.com/coreutils/gnulib> の gnulib は、GNU プロジェクトが共有する、移植性のためのコードの集まりである。OS ごとに異なる `printf` や `getopt`、ファイル走査（`fts`）などを、各プロジェクトが自前で書かずに済ませる。

9.12 の `bootstrap.conf` はcoreutils が使う gnulib のモジュールとして 324 個を挙げている。Git から取得したソースでは、gnulib は `gnulib` ディレクトリのサブモジュールとして取り込まれ、リリースの tarball には展開済みのコードが `lib/` に入っている。

```console
$ ls --version | head -3
ls (GNU coreutils) 9.12
Copyright (C) 2026 Free Software Foundation, Inc.
License GPLv3+: GNU GPL version 3 or later <https://gnu.org/licenses/gpl.html>.
```

## uutils という別の実装

uutils coreutils は<https://github.com/uutils/coreutils> で開発されている、coreutils の Rust による再実装である。ライセンスは MIT で、GNU 版との違いは「バグとして扱う」という方針で作られている。出力と終了ステータスを GNU と一致させることを第一の目標とし、Linux、macOS、Windows、FreeBSD などで同じコマンドを使えるようにすることも目指している。

0.13.0 は `coreutils` という一つの実行ファイル（マルチコールバイナリ）としてビルドされる。最初の引数でコマンドを選ぶほか、実行ファイルへのシンボリックリンクの名前でも選べる。

```console
$ coreutils --version
coreutils 0.13.0 (multi-call binary)
$ coreutils ls --version
ls (uutils coreutils) 0.13.0
$ coreutils --list | wc -l
107
```

README によれば、uutils は Ubuntu 25.10 から既定で入る。Ubuntu 26.04 のイメージに入っているものを確かめると、`coreutils-from-uutils` というパッケージが `/usr/bin/ls` などのリンクを提供し、GNU 版は `gnu-coreutils` として別に入っている。

```console
$ dpkg -l coreutils-from-uutils gnu-coreutils rust-coreutils | tail -3 | awk '{print $2, $3}'
coreutils-from-uutils 0.0.0~ubuntu25
gnu-coreutils 9.7-3ubuntu2.1
rust-coreutils 0.10.0-1ubuntu2~26.04.1
$ ls --version | head -1
ls (GNU coreutils) 9.12
```

ここでの `ls` は GNU 9.12（本書でソースから入れたもの）である。素の Ubuntu 26.04 では、同じコマンドが uutils 0.10.0 を名乗る。
