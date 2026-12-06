# `--pre` / `--pre-glob`: 任意のコマンドで変換する

仕様書が PDF で配られている。`rg` で検索したいが、PDF は `-a` を付けても検索できない。

```console
$ rg -a timeout docs/spec.pdf; echo "exit=$?"
exit=1
```

PDF は、本文が圧縮されていたり、文字が離れて配置されていたりするためである。`pdftotext` というコマンドで、PDF をテキストにしてから検索すれば、見つかる。

```console
$ pdftotext docs/spec.pdf - | rg timeout
The default timeout is 30 seconds.
```

ファイルごとに変換するのは手間なので、`--pre` で、変換のコマンドを `rg` に任せる。

## `--pre`: 変換のコマンドを指定する

`--pre` にはコマンドを 1 つだけ渡す。`rg` は、検索する各ファイルについて、そのコマンドを実行する。ファイルのパスを最初で唯一の引数に、ファイルの中身を標準入力に渡し、標準出力に出力された内容を検索する。

`pdftotext` を、この約束に合わせるシェルスクリプトを書く。

```console
$ printf '#!/bin/sh\nexec pdftotext - -\n' > pre.sh
$ chmod +x pre.sh
$ cat pre.sh
#!/bin/sh
exec pdftotext - -
$ rg --pre ./pre.sh Commentz docs/spec.pdf
4:The Commentz-Walter algorithm is not used here.
```

`pre.sh` は、`PATH` の通ったディレクトリに置くか、`./pre.sh` のように、パスを付けて渡す。

## 変換できないファイルでは失敗する

`--pre` は、検索するすべてのファイルに適用される。PDF ではないファイルを `pdftotext` に渡すと、変換が失敗して、エラーになる。

```console
$ rg --pre ./pre.sh -c timeout docs/architecture.md
rg: docs/architecture.md: preprocessor command failed: '"./pre.sh" "docs/architecture.md"': 
-------------------------------------------------------------------------------
Syntax Warning: May not be a PDF file (continuing anyway)
Syntax Error: Couldn't find trailer dictionary
Syntax Error: Couldn't find trailer dictionary
Syntax Error: Couldn't read xref table
-------------------------------------------------------------------------------
```

## `--pre-glob`: 変換するファイルを限る

`--pre-glob` に glob を渡すと、変換のコマンドが実行されるのは、glob に一致するファイルだけになる。ほかのファイルはそのまま検索される。

```console
$ rg --pre ./pre.sh --pre-glob '*.pdf' -c timeout docs
docs/architecture.md:1
docs/spec.pdf:1
```

PDF だけが変換され、Markdown のファイルは変換なしで検索された。変換のコマンドを起動する回数が減るので、ファイルが多いときは、検索も速くなる。

## ファイルの種類によって変換を変える

1 つのスクリプトで、ファイルの種類によって処理を分けることもできる。スクリプトは最初の引数にファイルのパスを受け取る。

```sh
#!/bin/sh
# pre.sh: PDF は pdftotext に通し、それ以外はそのまま出力する

case "$1" in
*.pdf)
  # 空のファイルを pdftotext に渡すとエラーになるので、判定する
  if [ -s "$1" ]; then
    exec pdftotext - -
  else
    exec cat
  fi
  ;;
*)
  exec cat
  ;;
esac
```

## 文字コードの変換に使う

`--pre` は、PDF のような特殊な形式だけでなく、文字コードの変換にも使える。Shift_JIS のファイルは `-E shift_jis` で検索できるが（[「`-E`: UTF-8 以外の文字コードを検索する」](../encoding/encoding.md)）、`iconv` を使って UTF-8 に変換するスクリプトを渡す方法もある。

```console
$ printf '#!/bin/sh\niconv -f SHIFT_JIS -t UTF-8\n' > sjis.sh
$ chmod +x sjis.sh
$ rg --pre ./sjis.sh --pre-glob 'sjis*' 'タイムアウト' legacy
legacy/sjis.txt
2:タイムアウトは30秒
```
