# 環境変数

環境変数を使うと、コマンドを書き換えずに、ImageMagick の動作を変えられる。設定ファイルを探す場所、資源の上限、数値の表示の精度などが決められる。スクリプトの先頭や、サービスの設定にまとめて書いておくと、呼び出す側のコマンドを変えずに済む。

## 資源の上限

資源の上限は `MAGICK_` で始まり `_LIMIT` で終わる環境変数で決められる。現在の上限は `magick -list resource` で見られる。

```console
$ magick -list resource
Resource limits:
  Width: 36.0288PP
  Height: 36.0288PP
  Area: 63.7291GP
  List length: unlimited
  Memory: 14.8381GiB
  Map: 29.6762GiB
  Disk: unlimited
  File: 393216
  Thread: 7
  Throttle: 0
  Time: unlimited
```

何も決めなかったときの上限は、マシンの状態から決まる。7.1.2-36 のソースでは、`memory` は搭載しているメモリの大きさで、`map` はその 2 倍、`area` はその 4 倍の数（画素数として）になる。`thread` は並列に動かせる数（OpenMP が使えるスレッドの数から、OS のために 1 を引いた値。1 つしかなければ 1）、`file` は開いてよいファイルの数の 4 分の 3 である。`disk` と `time` は決めなければ無制限である。上の数値はこの本の実行環境のもので、手元では別の値になる。

メモリとスレッドの上限を、環境変数で下げる。

```console
$ MAGICK_THREAD_LIMIT=1 MAGICK_MEMORY_LIMIT=64MiB magick -list resource | grep -E 'Memory|Thread'
  Memory: 64MiB
  Thread: 1
```

幅の上限を 100 ピクセルにすると、320 ピクセルの `scene.png` は読めなくなる。

```console
$ env MAGICK_WIDTH_LIMIT=100 magick scene.png out.png
magick: Image width exceeds user limit in IHDR `scene.png' @ warning/png.c/MagickPNGWarningHandler/1534.
magick: Invalid IHDR data `scene.png' @ error/png.c/MagickPNGError/1308.
```

環境変数と、コマンドラインの `-limit`、`policy.xml` の関係は次のとおりである。

```console
$ MAGICK_THREAD_LIMIT=1 magick -list resource | grep Thread
  Thread: 1
$ MAGICK_THREAD_LIMIT=1 magick -limit thread 4 xc: -list resource null: | grep Thread
  Thread: 4
```

環境変数で 1 にした並列の数が、コマンドラインの `-limit thread 4` で 4 になった。**コマンドラインの `-limit` は環境変数より優先される。** ただし、どちらも、`policy.xml` の上限は超えられない（[「`policy.xml`: 何を許すかを決める」](policy.md)）。公式の文書にも、限度はセキュリティポリシーを厳しくできるが、緩められないとある。

```console
$ mkdir strict
$ printf '<policymap>\n  <policy domain="resource" name="width" value="256"/>\n</policymap>\n' > strict/policy.xml
$ MAGICK_CONFIGURE_PATH=$PWD/strict MAGICK_WIDTH_LIMIT=1KP magick -list resource | grep Width
  Width: 256P
```

環境変数で 1000 ピクセルを指定しても、`policy.xml` の 256 ピクセルのままである。

資源の環境変数と、`-limit` の名前、`policy.xml` の `name` は次のように対応する。値の書き方は、メモリ、ディスク、マップが `100MB` のような SI 接頭辞で、幅、高さ、面積が `100MP` のような画素の接頭辞である。

| 環境変数 | `-limit` と `policy.xml` の名前 | 内容 |
|---|---|---|
| `MAGICK_WIDTH_LIMIT` | `width` | 画像の幅の上限 |
| `MAGICK_HEIGHT_LIMIT` | `height` | 画像の高さの上限 |
| `MAGICK_AREA_LIMIT` | `area` | ピクセルキャッシュのメモリに置く画像の、幅×高さの上限 |
| `MAGICK_MEMORY_LIMIT` | `memory` | ピクセルキャッシュにヒープメモリから割り当てる量 |
| `MAGICK_MAP_LIMIT` | `map` | ピクセルキャッシュに割り当てるメモリマップの量 |
| `MAGICK_DISK_LIMIT` | `disk` | ピクセルキャッシュに使うディスクの量 |
| `MAGICK_FILE_LIMIT` | `file` | 開いたままにするピクセルキャッシュのファイルの数 |
| `MAGICK_LIST_LENGTH_LIMIT` | `list-length` | 画像リストの長さ |
| `MAGICK_THREAD_LIMIT` | `thread` | 並列に動かすスレッドの数 |
| `MAGICK_THROTTLE_LIMIT` | `throttle` | CPU を譲る時間（ミリ秒） |
| `MAGICK_TIME_LIMIT` | `time` | 処理にかけられる時間（秒） |

これらの上限が実際の処理でどう働くかは、[「`-limit`: メモリとディスクの上限を決める」](../performance/limits.md)で確かめる。

## 設定ファイルの場所

| 環境変数 | 内容 |
|---|---|
| `MAGICK_CONFIGURE_PATH` | 設定ファイル（`.xml`）を探すディレクトリ。`:` で区切って複数書ける。ほかより先に探される |
| `MAGICK_HOME` | ビルドしたままで、インストールしていない ImageMagick の、最上位のディレクトリ |
| `XDG_CONFIG_HOME` | 存在すれば、`$XDG_CONFIG_HOME/ImageMagick` も探される（`XDG_CACHE_HOME` ではない） |
| `HOME` | 存在すれば、`$HOME/.config/ImageMagick` も探される |
| `MAGICK_CODER_MODULE_PATH` | 形式を実装するモジュールを探すディレクトリ |
| `MAGICK_FILTER_MODULE_PATH` | `-process` で呼ぶフィルターのモジュールを探すディレクトリ |
| `MAGICK_FONT_PATH` | フォントのファイルを探すディレクトリ |

探す順番は[「設定ファイル」](README.md)にある。

## 表示と一時ファイル

`MAGICK_PRECISION` は、数値を表示するときの、有効数字の桁数を決める。コマンドラインの `-precision` と同じ働きである。

```console
$ magick xc: -format '%[fx:1/3]\n' info:
0.333333
$ MAGICK_PRECISION=3 magick xc: -format '%[fx:1/3]\n' info:
0.333
$ magick -precision 3 xc: -format '%[fx:1/3]\n' info:
0.333
```

`MAGICK_TEMPORARY_PATH` は、ピクセルキャッシュがディスクを使うときの一時ファイルを置くディレクトリを決める。既定では、システムの一時ディレクトリが使われる。大きな画像を処理するときの、一時ファイルの場所は[「`-limit`: メモリとディスクの上限を決める」](../performance/limits.md)で確かめる。

そのほかに、公式の文書は次の環境変数を挙げている。この本では動作を確かめていない。

| 環境変数 | 内容 |
|---|---|
| `MAGICK_DEBUG` | `-debug` と同じ。デバッグの出力を決める |
| `MAGICK_DATE_PRECISION` | 日時を表示するときの、最大の文字数 |
| `MAGICK_OCL_DEVICE` | `off` にすると、OpenCL による高速化を止める |
| `MAGICK_SHRED_PASSES` | 一時ファイルを消す前に、0 や乱数で上書きする回数 |
| `MAGICK_SYNCHRONIZE` | `true` にすると、ディスクのキャッシュへの書き込みを、そのたびに同期する |
| `SOURCE_DATE_EPOCH` | パイプラインでのビルドのために、日時を固定する UNIX 時刻 |
| `LD_LIBRARY_PATH` | ImageMagick の共有ライブラリを探すパス |
| `MAGICK_ERRORMODE` | エラーのときの処理の方法（Windows のみ） |
