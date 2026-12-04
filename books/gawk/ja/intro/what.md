# `gawk` とはなにか

シェルのパイプで `grep` と `cut` と `sort` をつないでいるうちに、「この列がこの値の行について、別の列を足し合わせたい」という処理に行き当たる。コマンドを重ねても書きにくいその処理を、一つのコマンドで書けるようにしたのが awk という言語である。

gawk は awk の GNU プロジェクトによる実装である。C 言語で書かれていて、ライセンスは GNU General Public License のバージョン 3 以降（GPLv3+）である。ソースは <https://git.savannah.gnu.org/git/gawk.git> で公開され、開発の拠点は <https://savannah.gnu.org/projects/gawk> にある。1993 年の終わりから Arnold Robbins が保守している。

## awk の来歴

awk の名前は設計者の Alfred V. Aho、Peter J. Weinberger、Brian W. Kernighan の頭文字から来ている。最初のバージョンは 1977 年に AT&T ベル研究所で書かれた。1985 年の新しいバージョンでユーザー定義関数、複数の入力、実行時に組み立てる正規表現が加わった。その後、POSIX の標準が awk の仕様を明確にした。

gawk は 1986 年に Paul Rubin が書き、Jay Fenlason が仕上げた。その後に David Trueman と Arnold Robbins が新しい awk との互換性を整え、5.4.2 の README によれば、gawk は Brian Kernighan の awk の上位互換で、2024 年の POSIX 標準にもほぼ準拠している。標準の範囲を超えて足した機能が、本書の第 2 部の最後の章、[「`gawk` の拡張」](../ext/README.md)で扱うものである。

| バージョン | 加わった主な機能 |
|---|---|
| 4.0（2011 年） | awk のプログラムを 1 行ずつ追えるデバッガ（`--debug`）が加わった |
| 5.3.0 | `--csv`: CSV を読む |
| 5.4.0 | 正規表現エンジンの既定が MinRX になった |

## パターンとアクションの組

awk のプログラムは条件（パターン）と処理（アクション）を波かっこで組にして並べたものである。gawk は入力を一行（レコード）ずつ読み、パターンが真になる行にだけ、アクションを実行する。

```console
$ gawk '$9 >= 500 { print $1, $7 }' access.log
198.51.100.7 /api/login
```

`$9 >= 500` がパターンで、9 列目が 500 以上の行を選ぶ。`{ print $1, $7 }` がアクションで、1 列目と 7 列目を出力する。パターンを省くと全行が対象になり、アクションを省くと行全体が出力される。

## ほかの awk との関係

awk には gawk のほかに、Brian Kernighan の awk（BWK awk）、`mawk`、BusyBox に含まれる awk などの実装がある。`awk` というコマンド名で呼ばれるものがどの実装かは、環境で決まる。この本を書いた環境の Ubuntu では、`awk` は `mawk` を指していた。

gawk だけの機能（`gensub()`、`BEGINFILE`、`PROCINFO` など）を使ったスクリプトは、ほかの awk では動かない。そのため、本書では gawk の機能を使う例を `gawk` と書き、`awk` とは書かない。付録の[「`mawk` や BusyBox の awk との違い」](../appendix/others.md)に、動かして確かめた違いを載せた。
