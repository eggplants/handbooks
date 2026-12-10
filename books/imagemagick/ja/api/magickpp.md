# Magick++: C++ から使う

アップロードされた写真を縮めて保存する処理を、C++ のサーバーに組み込みたい。コマンドを起動する代わりに、Magick++ を使うと、画像を `Magick::Image` というオブジェクトで持ち、`-resize` のような操作を、メソッドとして呼べる。

## 最初のプログラム

スマートフォンの写真を、幅 100 ピクセルのサムネイルにするプログラムを書く。向きを直し、撮影情報を消し、品質 80 の JPEG で書く。

```console
$ cat > thumb.cpp <<'EOF'
#include <Magick++.h>
#include <iostream>

int main(int argc, char **argv)
{
  Magick::InitializeMagick(*argv);
  if (argc != 3) {
    std::cerr << "usage: thumb INPUT OUTPUT" << std::endl;
    return 2;
  }
  try {
    Magick::Image image;
    image.read(argv[1]);
    image.autoOrient();
    image.resize(Magick::Geometry("100x"));
    image.strip();
    image.quality(80);
    image.write(argv[2]);
    std::cout << image.columns() << "x" << image.rows() << std::endl;
  } catch (Magick::Exception &error) {
    std::cerr << "error: " << error.what() << std::endl;
    return 1;
  }
  return 0;
}
EOF
```

`Magick::InitializeMagick` は、最初に 1 度呼ぶ。実行ファイルの場所を渡すために、`*argv` を添える。画像は `Magick::Image` のオブジェクトで、`read` で読み込み、メソッドで加工し、`write` で書く。`Magick::Geometry` には、コマンドラインと同じ書式の文字列を渡せる。

コンパイルするときのオプションは、`Magick++-config` に出させる。

```console
$ Magick++-config --cxxflags --libs
-I/usr/local/include/ImageMagick-7 -fopenmp -DMAGICKCORE_HDRI_ENABLE=1 -DMAGICKCORE_QUANTUM_DEPTH=16 -DMAGICKCORE_CHANNEL_MASK_DEPTH=32
-L/usr/local/lib -lMagick++-7.Q16HDRI -lMagickWand-7.Q16HDRI -lMagickCore-7.Q16HDRI
$ g++ -std=c++17 thumb.cpp -o thumb $(Magick++-config --cxxflags --libs)
$ ./thumb phone.jpg cpp.jpg
100x133
```

ライブラリの名前にある `Q16HDRI` はビルドの設定（1 チャンネル 16 ビットの Q16 と、HDRI）である。ビルドが違えば名前も変わるので、オプションは手で書かずに、`Magick++-config` に出させる。`pkg-config --cflags --libs Magick++-7.Q16HDRI` でも、同じオプションが得られる。

## コマンドと同じ結果になる

同じ処理を、コマンドで行って、結果を比べる。

```console
$ magick phone.jpg -auto-orient -resize 100x -strip -quality 80 cli.jpg
$ cmp cpp.jpg cli.jpg && echo 'バイト単位で同じ'
バイト単位で同じ
```

C++ のプログラムが書いた `cpp.jpg` は、コマンドの `cli.jpg` と、バイト単位で同じだった。Magick++ のメソッドはコマンドのオプションと同じ処理を呼んでいる。コマンドで試した処理の結果を、そのままプログラムに移せる。

## 例外: 警告も例外になる

Magick++ は読み込みや書き出しの失敗を、例外で知らせる。例外のクラスは基底の `Magick::Exception` から、`Magick::Error` と `Magick::Warning` が派生する。ファイルがないなどの失敗は `Error`、画像は読めたが問題があった場合は `Warning` である。

途中で切れた JPEG を使って、2 つを区別する。

```console
$ head -c 4000 photo.jpg > cut.jpg
$ cat > check.cpp <<'EOF'
#include <Magick++.h>
#include <iostream>

int main(int argc, char **argv)
{
  Magick::InitializeMagick(*argv);
  Magick::Image image;
  try {
    image.read(argv[1]);
    std::cout << "read: no exception" << std::endl;
  } catch (Magick::Warning &warning) {
    std::cout << "warning: " << warning.what() << std::endl;
  } catch (Magick::Error &error) {
    std::cout << "error: " << error.what() << std::endl;
    return 1;
  }
  std::cout << "size: " << image.columns() << "x" << image.rows() << std::endl;
  Magick::Blob blob;
  image.magick("PNG");
  image.write(&blob);
  std::cout << "blob: " << blob.length() << " bytes" << std::endl;
  return 0;
}
EOF
$ g++ -std=c++17 check.cpp -o check $(Magick++-config --cxxflags --libs)
$ ./check photo.jpg
read: no exception
size: 320x200
blob: 23838 bytes
$ ./check cut.jpg
warning: check: Premature end of JPEG file `cut.jpg' @ warning/jpeg.c/JPEGWarningHandler/670
size: 320x200
blob: 7097 bytes
$ ./check nofile.jpg
error: check: unable to open image 'nofile.jpg': No such file or directory @ error/blob.c/OpenBlob/3727
```

**`read` は、警告があると、画像を読み込んだあとで、`Magick::Warning` を投げる。** 途中で切れた `cut.jpg` は、警告の例外が出たあとも、320×200 の画像として使える。`Warning` を `Error` より先に捕まえて、警告だけなら、そのまま続ける。`Error` は、画像が読めなかったことを表す。

コマンドの `magick` も同じ `cut.jpg` で警告を出すが、終了コードは 0 で、画像は書かれる。

```console
$ magick cut.jpg out.png
magick: Premature end of JPEG file `cut.jpg' @ warning/jpeg.c/JPEGWarningHandler/670.
magick: Corrupt JPEG data: premature end of data segment `cut.jpg' @ warning/jpeg.c/JPEGWarningHandler/670.
$ magick identify out.png
out.png PNG 320x200 320x200+0+0 8-bit sRGB 7097B 0.000u 0:00.000
```

## メモリ上に書く: `Magick::Blob`

`check.cpp` の後半では `Magick::Blob` に、PNG の画像を書いた。`Blob` は、メモリ上のバイト列で、ファイルを経由せずに、画像をネットワークで送りたいときなどに使う。`write` に、ファイル名の代わりに `Blob` のポインターを渡す。形式は先に `magick("PNG")` で決める。

## オプションとメソッドの対応

コマンドのオプションは多くが、`Magick::Image` のメソッドとして用意されている。この本で扱ったオプションの対応を、いくつか挙げる。

| コマンド | メソッド |
|---|---|
| `-auto-orient` | `autoOrient()` |
| `-resize 100x` | `resize(Magick::Geometry("100x"))` |
| `-thumbnail 100x` | `thumbnail(Magick::Geometry("100x"))` |
| `-crop 300x300+0+0` | `crop(Magick::Geometry("300x300+0+0"))` |
| `-extent 400x400` | `extent(Magick::Geometry("400x400"))` |
| `-rotate 90` | `rotate(90)` |
| `-blur 0x2` | `blur(0, 2)` |
| `-strip` | `strip()` |
| `-quality 80` | `quality(80)` |
| `-depth 8` | `depth(8)` |
| `-density 150` | `density(Magick::Point(150, 150))` |
| `-colorspace Gray` | `colorSpace(Magick::GRAYColorspace)` |
| `-trim` | `trim()` |
| `-composite` | `composite(...)` |

メソッドの一覧はソースの `Magick++/lib/Magick++/Image.h` にある。ここに挙げたメソッドの名前は、ヘッダーで確かめた。引数の細かな型はヘッダーか、公式の文書で確かめる。
