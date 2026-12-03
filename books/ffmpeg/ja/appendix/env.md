# 環境変数

`ffmpeg` には、設定ファイルがない。ふるまいはコマンドラインのオプションで決まり、環境変数が関わる場面は少ない。FFmpeg 9.1 のコマンドラインツールが読む環境変数を、用途ごとに挙げる。

| 環境変数 | 内容 |
|---|---|
| `FFREPORT` | 設定すると、`-report` を付けたのと同じようにログをファイルに残す |
| `AV_LOG_FORCE_NOCOLOR` | 設定すると、ログに色を付けない |
| `AV_LOG_FORCE_COLOR` | 設定すると、出力先が端末でなくてもログに色を付ける |
| `FFMPEG_DATADIR` | `-pre` で読むプリセットのファイルを探すディレクトリ |
| `http_proxy` | HTTP で入力を読むときに使うプロキシ |
| `no_proxy` | プロキシを使わないホストの一覧 |

## `FFREPORT`: ログをファイルに残す

`FFREPORT` に何か値を設定して実行すると、`-report` を付けたときと同じく、カレントディレクトリにログのファイルができる。コマンドラインを変えずにログを取れるので、ほかのプログラムが内部で呼んでいる `ffmpeg` を調べるときに使える。

値に `file=ファイル名:level=数値` の形を書くと、ファイル名とログの水準を指定できる。

```console
$ FFREPORT=file=report.log:level=32 ffmpeg -v error -i input.mp4 -c copy output.mkv
$ head -5 report.log
ffmpeg started on 2026-12-03 at 14:32:52
Report written to "report.log"
Log level: 32
Command line:
ffmpeg -v error -i input.mp4 -c copy output.mkv
```

`level` は数値で書く。`32` が `info`、`48` が `debug` にあたる。指定しなければ `debug` になる。`file` の中の `%p` はプログラムの名前に、`%t` は日付と時刻に置き換えられる。

## 色を付ける、付けない

`ffmpeg` は、出力先が端末のときだけ、エラーを赤、警告を黄色で表示する。ログをファイルやパイプに流すと、色は付かない。`AV_LOG_FORCE_NOCOLOR` を設定すると、端末でも色を付けない。逆に `AV_LOG_FORCE_COLOR` を設定すると、端末でなくても色を付ける。

```console
$ AV_LOG_FORCE_NOCOLOR=1 ffmpeg -i input.mp4 output.mkv
```

どちらも、値は何でもよい。設定されているかどうかだけが見られる。

## 終了コード

環境変数ではないが、スクリプトから `ffmpeg` を呼ぶときに必要になるので、ここに書いておく。`ffmpeg` は、成功すると 0 を、失敗すると 0 以外を返す。

```console
$ ffmpeg -v error -i input.mp4 -t 1 -y ok.mp4; echo "exit=$?"
exit=0
$ ffmpeg -v error -i missing.mp4 out.mp4; echo "exit=$?"
[in#0 @ 0x5b5af7ff7940] Error opening input: No such file or directory
Error opening input file missing.mp4.
Error opening input files: No such file or directory
exit=254
```

0 以外の値は失敗の種類によって変わるが、値の意味は文書になっていない。スクリプトでは 0 かどうかだけを見る。

`Ctrl+C` で途中で止めたとき、`ffmpeg` はそこまでの出力を正しく閉じてから、終了コード 255 で終了する。途中までの動画として再生できるファイルが残るので、出力のファイルがあるかどうかでは、最後まで変換できたかを判断できない。終了コードで判断する。
