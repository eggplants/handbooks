# `sed` とはなにか

sed（stream editor）は、入力のストリーム（ファイル、またはパイプラインの出力）に、基本的なテキスト変換を施すコマンドである。ストリームを一回読むだけで処理が終わるので、エディターで開くよりも軽く、ファイルの大きさにもほとんど左右されない。

## 開発の場所とライセンス

GNU sed は GNU プロジェクトのひとつで、公式の情報は <https://www.gnu.org/software/sed/> にある。ソースは <https://cgit.git.savannah.gnu.org/cgit/sed.git> の Git リポジトリに置かれている。実装は C である。ライセンスは GPL v3 以降で、マニュアルは GNU Free Documentation License 1.3 で配布されている。

`sed --version` の出力は作者として Jay Fenlason、Tom Lord、Ken Pizzini、Paolo Bonzini、Jim Meyering、Assaf Gordon を挙げている。ソースの `AUTHORS` によると、最初の作者は Jay Fenlason で、現在は Jim Meyering と Assaf Gordon が保守している。

sed という名前のコマンドは GNU 版だけではない。macOS や FreeBSD に付属する sed は BSD 版で、BusyBox（Alpine Linux など）にも独自の sed が入っている。どれも POSIX で定められた共通部分を持つが、GNU 版は多くの拡張を足している。本書は GNU sed を扱い、拡張の部分は移植するときに気づけるように、そのつど示す。

## `sed` が向いている仕事

sed の仕事は次の三つに大別できる。

- 行の選択: 行番号や、正規表現に合う行を選んで、出力する、または捨てる。
- 行内の置換: 行の中の文字列を、別の文字列に置き換える。
- 行の挿入と複数行の加工: 行を足す、入れ替える、複数行を一行につなぐ。

中でも置換は、最初に覚えるコマンドである。例えば、`hello.txt` の `hello` を `HELLO` に直すには、次のように書く。

```console
$ cat hello.txt
hello world
hello sed
goodbye world
$ sed 's/hello/HELLO/' hello.txt
HELLO world
HELLO sed
goodbye world
```

`s/hello/HELLO/` が sed に渡した規則（スクリプト）である。このように、スクリプトは多くの場合、短い一行で書ける。

## awk や perl との使い分け

行を欄（フィールド）に分けて計算したいときは awk が、複雑な正規表現や複数行にまたがる加工が要るときは perl が向く。sed は行をそのまま見て、置換や削除をするだけの作業を短く書くのに向く。条件分岐や繰り返しも書けるが、本書の後半で見るように、読みやすいとは言いにくい。読み手を選ぶスクリプトになりそうなら、別のコマンドに切り替える判断も要る。
