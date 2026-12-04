# `r` / `R` / `w` / `W`: ファイルを読み書きする

## `r`: ファイルの中身を、行のあとに入れる

`r ファイル名` は指定した行のあとに、そのファイルの中身を丸ごと出力する。

```console
$ cat hello.txt
hello world
hello sed
goodbye world
$ seq 3 | sed '2r hello.txt'
1
2
hello world
hello sed
goodbye world
3
```

ファイルが存在しなければ、何も出力せず、エラーにもならない。

```console
$ seq 3 | sed '$r nofile'
1
2
3
```

行番号 0 を指定すると、最初の行の前に、ファイルの中身を入れられる。

```console
$ seq 3 | sed '0r hello.txt'
hello world
hello sed
goodbye world
1
2
3
```

## `R`: ファイルから 1 行ずつ読む

`R ファイル名` は実行するたびに、ファイルから次の 1 行を読んで出力する。ファイルの行が尽きたら、それ以降は何も出力しない。

```console
$ seq 3 | sed 'R hello.txt'
1
hello world
2
hello sed
3
goodbye world
```

2 つのファイルの行を、交互に並べるのに使える。

## `w`: パターン空間をファイルに書く

`w ファイル名` はパターン空間をファイルに書く。ファイルは sed の実行を始めたときに、空に作り直される（書く行がなくても、空のファイルが残る）。

```console
$ sed -n '/an/w out.txt' fruits.txt
$ cat out.txt
banana
```

ファイル名に `/dev/stdout` を指定すると標準出力に、`/dev/stderr` なら標準エラー出力に書く。`-i` と一緒に使うときは、書き換えるファイルではなく、画面に出したい行をここへ書く。

```console
$ seq 3 | sed -n 'w /dev/stdout'
1
2
3
```

## `W`: 最初の行だけをファイルに書く

`W` はパターン空間の最初の改行までを書く。複数行がパターン空間に入っているときに使う。

## 読み書きするファイルは `--sandbox` で禁止できる

`r`、`R`、`w`、`W` と、`e`、`s///e`、`s///w` は、ファイルを読み書きし、あるいはコマンドを実行する。信頼できない入力から作ったスクリプトを実行するときは、`--sandbox` を付ける。これらを含むスクリプトは、実行前にエラーになる。

```console
$ sed --sandbox 'w out' hello.txt
sed: -e expression #1, char 1: e/r/w commands disabled in sandbox mode
```
