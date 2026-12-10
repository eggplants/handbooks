# `policy.xml`: 何を許すかを決める

自分の手元の画像を変換するだけなら、ImageMagick に制限は要らない。ところが、利用者がアップロードした画像を処理するサーバーでは、話が変わる。幅と高さに途方もない値を書いた画像でメモリを使い切られる。`@` で始まるファイル名で、サーバー上のファイルを読まされる。Ghostscript のような外部のプログラムを、意図しない形で呼び出される。こうした使われ方を防ぐために、何を許すかを `policy.xml` に書く。

![ImageMagick は、ファイル名、形式、外部のプログラム、資源の四つについて、policy.xml の規則と照らし合わせる。禁止する規則がなければ実行され、禁止されるとエラーで止まる](../images/policy-flow.svg)

## 初期状態は、何も禁止していない

ソースからビルドして入れた 7.1.2-36 は、何も禁止していない。`magick -list policy` の出力は空で、`policy.xml` の中の有効な規則は 1 行だけである。

```console
$ magick -list policy | wc -l
0
$ grep -n '^  <policy ' /usr/local/etc/ImageMagick-7/policy.xml
83:  <policy domain="Undefined" rights="none"/>
```

この 1 行（`domain="Undefined"`）は、何も制限しない。公式の文書にも、ImageMagick は禁止されなければ許すものとして作られ、初期状態は開いているとある。Docker のコンテナのように、閉じた環境で使うことを想定した選択である。信頼できない画像を受け取る場合は、利用者の側で閉じる。

## 規則の書き方

`policy.xml` には `policy` の要素を並べる。次の 3 つは、禁止する例である。

```xml
<policymap>
  <policy domain="coder" rights="none" pattern="{PDF,PS,EPS}"/>
  <policy domain="resource" name="width" value="256"/>
  <policy domain="path" rights="none" pattern="@*"/>
</policymap>
```

`domain` で、何についての規則かを決める。

| `domain` | 対象 | 書き方 |
|---|---|---|
| `resource` | 幅、高さ、メモリ、時間などの上限 | `name` と `value` |
| `coder` | 形式（PDF、PNG など）の読み書き | `pattern` と `rights` |
| `module` | 形式を実装する部品の読み書き | `pattern` と `rights` |
| `delegate` | 外部のプログラムの呼び出し | `pattern` と `rights` |
| `filter` | `-process` で読み込む拡張 | `pattern` と `rights` |
| `path` | ファイル名の模様 | `pattern` と `rights` |
| `system` | メモリ要求の上限、プロファイルの大きさ、シンボリックリンクの扱い | `name` と `value` |
| `cache` | ピクセルキャッシュの動作 | `name` と `value` |

`pattern` は、`*` や `{PDF,PS}` を使える模様である。`rights` には、許す操作を書く。`read`、`write`、`read|write`、`none` を使い、`none` は何も許さない。**`rights="write"` だけを書いた形式は書き出せるが、読み込めない。** 読み込みを禁じて、書き出しだけを残したいときの書き方である。

`coder` は形式の名前で、`module` は、その形式を実装する部品の名前で判定される。読み書きのとき、両方が調べられる。

## 試す

`/usr/local/etc` の `policy.xml` を書き換えるには、管理者の権限が要る。試すだけなら、環境変数 `MAGICK_CONFIGURE_PATH` に、別のディレクトリを渡す。このディレクトリを先に探して、見つけた `policy.xml` を読む。

```console
$ mkdir strict
$ cat > strict/policy.xml <<'EOF'
<policymap>
  <policy domain="coder" rights="none" pattern="{PDF,PS,EPS}"/>
  <policy domain="resource" name="width" value="256"/>
  <policy domain="path" rights="none" pattern="@*"/>
</policymap>
EOF
$ export MAGICK_CONFIGURE_PATH=$PWD/strict
```

これ以降、`magick` は、この規則を守る。まず、PDF の読み込みを試す。

```console
$ printf '%%!PS\n/Helvetica findfont 20 scalefont setfont 10 10 moveto (x) show showpage\n' > t.ps
$ gs -q -dBATCH -dNOPAUSE -sDEVICE=pdfwrite -sOutputFile=t.pdf t.ps
$ magick 't.pdf[0]' page.png
magick: attempt to perform an operation not authorized by the security policy `PDF' @ error/constitute.c/IsCoderAuthorized/456.
```

`security policy` という言葉を含むエラーで止まった。`PDF` が、禁止した形式の名前である。`path` の規則は `@` で始まるファイル名を止める。

```console
$ echo scene.png > list.txt
$ magick @list.txt out.png
magick: attempt to perform an operation not authorized by the security policy `@list.txt' @ error/blob.c/OpenBlob/3461.
```

幅の上限は 256 ピクセルである。320 ピクセルの `scene.png` は読めず、128 ピクセルの `logo.png` は読める。

```console
$ magick scene.png out.png
magick: Image width exceeds user limit in IHDR `scene.png' @ warning/png.c/MagickPNGWarningHandler/1534.
magick: Invalid IHDR data `scene.png' @ error/png.c/MagickPNGError/1308.
$ magick logo.png out.png
```

**`-limit` では、`policy.xml` の上限を超えられない。** `-limit` は、上限をさらに厳しくするためのもので、緩めるためのものではない。

```console
$ magick -limit width 1KP scene.png out.png
magick: Image width exceeds user limit in IHDR `scene.png' @ warning/png.c/MagickPNGWarningHandler/1534.
magick: Invalid IHDR data `scene.png' @ error/png.c/MagickPNGError/1308.
```

## 順番: あとに書いた規則が勝つ

同じ対象に複数の規則が当たるときは、あとに書いた規則が勝つ。そのため、先に広く禁止してから、必要なものだけを許す書き方ができる。次の規則はすべての形式を禁止し、そのあとで、GIF、JPEG、PNG、WebP だけを許す。

```console
$ mkdir allow
$ cat > allow/policy.xml <<'EOF'
<policymap>
  <policy domain="module" rights="none" pattern="*"/>
  <policy domain="module" rights="read | write" pattern="{GIF,JPEG,PNG,WEBP}"/>
</policymap>
EOF
$ export MAGICK_CONFIGURE_PATH=$PWD/allow
$ magick scene.png out.jpg
$ magick scene.png out.tif
magick: attempt to perform an operation not authorized by the security policy `TIFF' @ error/static.c/RegisterStaticModule/240.
$ magick icon.svg out.png
magick: attempt to perform an operation not authorized by the security policy `SVG' @ error/static.c/RegisterStaticModule/240.
magick: delegate failed `'rsvg-convert' --dpi-x %x --dpi-y %y -o '%o' '%i'' @ error/delegate.c/InvokeDelegate/1998.
magick: attempt to perform an operation not authorized by the security policy `SVG' @ error/static.c/RegisterStaticModule/240.
magick: no decode delegate for this image format `SVG' @ error/constitute.c/ReadImageInternal/774.
$ magick -size 20x20 xc:red out.png
magick: no decode delegate for this image format `xc:red' @ error/constitute.c/ReadImageInternal/739.
```

JPEG と PNG の変換は通り、TIFF の書き出しと、SVG の読み込みは止まった。`xc:` で単色の画像を作る操作も止まる。`xc:` も、形式の一つとして扱われるためである。許可リストを書くときは、必要な操作が止まらないかを、実際に確かめる。

順番を入れ替えると、すべてが禁止になる。許したものを、あとの `*` の禁止が打ち消すためである。

```console
$ mkdir reversed
$ cat > reversed/policy.xml <<'EOF'
<policymap>
  <policy domain="module" rights="read | write" pattern="{GIF,JPEG,PNG,WEBP}"/>
  <policy domain="module" rights="none" pattern="*"/>
</policymap>
EOF
$ env MAGICK_CONFIGURE_PATH=$PWD/reversed magick scene.png out.jpg
magick: attempt to perform an operation not authorized by the security policy `PNG' @ error/static.c/RegisterStaticModule/240.
magick: no decode delegate for this image format `scene.png' @ error/constitute.c/ReadImageInternal/739.
```

`policy.xml` が複数の場所にあるときも、読み込んだ順番で、同じ決まりが働く。`MAGICK_CONFIGURE_PATH` に 2 つのディレクトリを渡して、同じ項目に別の値を書くと、あとに読み込んだほうの値になる。

```console
$ mkdir one two
$ printf '<policymap>\n  <policy domain="resource" name="thread" value="1"/>\n</policymap>\n' > one/policy.xml
$ printf '<policymap>\n  <policy domain="resource" name="thread" value="3"/>\n</policymap>\n' > two/policy.xml
$ MAGICK_CONFIGURE_PATH=$PWD/one:$PWD/two magick -list resource | grep Thread
  Thread: 3
$ MAGICK_CONFIGURE_PATH=$PWD/two:$PWD/one magick -list resource | grep Thread
  Thread: 1
```

`$HOME/.config/ImageMagick` は、`MAGICK_CONFIGURE_PATH` より、あとに読み込まれる。**利用者のホームの設定がシステムの設定を上書きできる。** 利用者を信用できない環境では、ホームの設定が効かないように、実行する環境を決める。

## 効いているかを確かめる

`magick -list policy` で、いま有効な規則を確かめられる。ただし、7.1.2-36 では、`name` を持つ規則（`resource`、`cache`、`system`）だけが出る。

```console
$ unset MAGICK_CONFIGURE_PATH
$ MAGICK_CONFIGURE_PATH=$PWD/strict magick -list policy

Path: /home/alice/work/strict/policy.xml
  Policy: Resource
    name: width
    value: 256
```

`strict/policy.xml` には、3 つの規則を書いたが、表示されたのは、`resource` の 1 つだけである。`coder` と `path` の規則は有効でも表示されない。形式やファイル名の規則は、`policy.xml` を直接読むか、実際にコマンドを実行して確かめる。

## 4 つの雛形

自分で一から書く代わりに、ソースの `config/` ディレクトリにある 4 つの雛形を使える。公式の文書によると、雛形は 7.1.1-16 から用意されている。ソースから入れるときは、`./configure --with-security-policy=` に、`open`、`limited`、`secure`、`websafe` のどれかを渡す。この本の環境は指定しなかったので、`open` である。

資源の上限は次のとおりである。`open` は、どれも決めていない。

| `resource` の項目 | `limited` | `secure` | `websafe` |
|---|---|---|---|
| `thread`（並列の数） | 4 | 2 | 4 |
| `time`（秒） | 240 | 120 | 30 |
| `memory` | 768MiB | 768MiB | 512MiB |
| `map` | 2GiB | 2GiB | 1024MiB |
| `area` | 32MP | 32MP | 32MP |
| `disk` | 2GiB | 2GiB | 2GiB |
| `list-length`（画像の枚数） | 64 | 32 | 16 |
| `width`、`height` | 16KP | 8KP | 8KP |

禁止する対象は次のとおりである。

| 対象 | `open` | `limited` | `secure` | `websafe` |
|---|---|---|---|---|
| MSL、URL、VIDEO（`module`） | 許す | 禁止 | 禁止 | 禁止 |
| MVG、PDF、PS、SVG、TXT、XPS の読み込み | 許す | 禁止 | 禁止 | 禁止 |
| `@` や `\|` で始まるファイル名、`/etc/*` | 許す | 禁止 | 禁止 | 禁止 |
| `-`（標準入力と標準出力） | 許す | 許す | 禁止 | 禁止 |
| 外部のプログラム（`delegate`）、`-process`（`filter`） | 許す | 許す | 禁止 | 禁止 |

`websafe` は、名前から、GIF、JPEG、PNG だけに限ると読めるが、雛形のファイルの説明にあるとおり、形式を限る規則を持たない。TIFF や PDF の書き出しも通る。`secure` の雛形を使って、何が止まるかを確かめる。

```console
$ mkdir secure
$ cp policy-secure.xml secure/policy.xml
$ export MAGICK_CONFIGURE_PATH=$PWD/secure
$ magick scene.png -resize 50% half.png
$ magick scene.png png:- | wc -c
magick: attempt to perform an operation not authorized by the security policy `-' @ error/blob.c/OpenBlob/3461.
magick: WriteBlob Failed `-' @ error/png.c/MagickPNGError/1308.
0
$ magick -size 9000x9000 xc:white big.png
magick: width or height exceeds limit `white' (9000x9000) > (8000x8000) @ error/cache.c/OpenPixelCache/3922.
```

変換そのものは通る。標準出力への書き出しは止まり、`wc` は 0 を数えた。8000 ピクセル（`8KP`）を超える画像も止まる。`8KP` の `K` は 1000 を表す。

## 雛形を選ぶ目安

どれが適切かは、受け取る画像を信頼できるかで決まる。信頼できる画像だけを扱うなら、`open` のままでよい。外から受け取る画像は `secure` から始めて、必要な機能を、止まらない範囲で緩める。変更したあとは、必要な操作が通ることと、禁止したい操作が止まることを、どちらも実行して確かめる。
