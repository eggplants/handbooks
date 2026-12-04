# 終了ステータス

sed の終了ステータスはシェルの `$?` で見られる。

| 値 | 意味 |
|---|---|
| 0 | 正常に終わった |
| 1 | スクリプトが不正（未知のコマンド、構文エラー、不正な正規表現、`--posix` での拡張の使用）。または、オプションが不正 |
| 2 | 入力のファイルを 1 つ以上開けなかった。開けたファイルは、そのまま処理される |
| 4 | 入出力のエラーなど、処理を続けられない深刻な障害。sed はすぐに終了する |

## 入力が開けなかったとき

読めないファイルがあっても、sed は残りのファイルを処理し、最後に終了ステータス 2 を返す。

```console
$ sed -n '1p' nofile.txt fruits.txt; echo $?
sed: can't read nofile.txt: No such file or directory
apple
2
```

## スクリプトが不正なとき

```console
$ sed 'k' fruits.txt; echo $?
sed: -e expression #1, char 1: unknown command: 'k'
1
```

メッセージは `-e expression #1, char 1: ...` の形で、何番目のスクリプトの何文字目で、問題を見つけたかを示す。`-f` で読んだファイルなら、ファイル名と行番号が出る。

## 書き込めなかったとき

```console
$ sed -n p fruits.txt > /dev/full; echo $?
sed: couldn't flush stdout: No space left on device
4
```

## `q` と `Q` で、自分で決める

`q` と `Q` は終了ステータスを数字で指定できる。[「`q` / `Q`: 途中で終了する」](../commands/quit.md)の例のように、検索結果をシェルスクリプトの条件分岐に使えば、`grep -q` に近い働きをさせられる。

```console
$ if sed -n '/cherry/q0;$q1' fruits.txt; then echo found; else echo missing; fi
found
```
