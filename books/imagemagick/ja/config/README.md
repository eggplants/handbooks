# 設定ファイル

ImageMagick の振る舞いの一部は、XML の設定ファイルで決まる。外部のプログラムを呼ぶ手順や、使える色の名前、フォントの一覧、そして何を許すかの規則が、すべて設定ファイルに書かれている。

```console
$ magick -list configure | grep -E '^(CONFIGURE_PATH|SHARE_PATH|PREFIX)'
CONFIGURE_PATH        /usr/local/etc/ImageMagick-7/
PREFIX                /usr/local
SHARE_PATH            /usr/local/share/ImageMagick-7
$ ls /usr/local/etc/ImageMagick-7
colors.xml
delegates.xml
log.xml
mime.xml
policy.xml
quantization-table.xml
thresholds.xml
type-apple.xml
type-dejavu.xml
type-ghostscript.xml
type-urw-base35-type1.xml
type-urw-base35.xml
type-windows.xml
type.xml
```

この環境では、設定ファイルは `/usr/local/etc/ImageMagick-7` に入っている。場所はインストールの方法で変わる。`magick -list configure` の `CONFIGURE_PATH` がその場所である。主なファイルと、中身を見るためのコマンドを並べる。

| ファイル | 内容 | 中身を見るコマンド |
|---|---|---|
| `policy.xml` | 何を許すかの規則と、資源の上限 | `magick -list policy` |
| `delegates.xml` | 形式の変換に使う外部のプログラム（Ghostscript など） | `magick -list delegate` |
| `colors.xml` | 色の名前 | `magick -list color` |
| `type.xml` と `type-*.xml` | フォントの定義 | `magick -list font` |
| `mime.xml` | MIME の種類と、ファイルの先頭の並びの対応 | `magick -list mime` |
| `thresholds.xml` | 順序ディザの閾値の表 | `magick -list threshold` |
| `log.xml` | `-debug` のログの出力先と書式 | `magick -list log` |
| `quantization-table.xml` | JPEG の量子化テーブル | なし |

`magick -list list` は、`-list` に渡せる種類をすべて並べる。設定ファイル以外の一覧も含み、このバージョンでは 83 種類ある。

```console
$ magick -list list | wc -w
83
```

## 設定ファイルを探す順番

同じ名前の設定ファイルが複数の場所にあると、見つかったものがすべて読み込まれる。Linux と Unix では次の順番で探す（公式の文書による）。

1. `$MAGICK_CONFIGURE_PATH`（`:` で区切って複数書ける）
2. `$PREFIX/etc/ImageMagick-7`
3. `$PREFIX/share/ImageMagick-7`
4. `$XDG_CACHE_HOME/ImageMagick`
5. `$HOME/.config/ImageMagick`
6. 実行ファイルの場所の `etc/ImageMagick`

`policy.xml` では、読み込む順番が規則の強さに効く。同じ項目を決める規則が複数あると、あとに読み込んだものが勝つ。確かめ方は次のページにある。

この章の 2 つのページで、次を扱う。

- 何を許すかを決める（[「`policy.xml`: 何を許すかを決める」](policy.md)）。
- 環境変数で、設定ファイルの場所や資源の上限を決める（[「環境変数」](environment.md)）。
