# プログラムから使う

コマンドで済む処理を、自分のプログラムの中から呼びたいときがある。外部のコマンドを起動する代わりに、ImageMagick のライブラリを、プログラムに組み込める。

ImageMagick は 3 つの API を持つ。公式の文書は次のように位置づけている。

| API | 言語 | 位置づけ |
|---|---|---|
| MagickCore | C | 低水準の API。構造体のメンバーに直接触れられる。熟練者向け |
| MagickWand | C | C から使うときに推奨される API。不透明な型と、取得と設定の関数で使う |
| Magick++ | C++ | オブジェクト指向の API。画像のオブジェクトにメソッドを呼ぶ |

この環境にビルドした ImageMagick には、3 つとも入っている。ヘッダーとライブラリは、`/usr/local` の下にある。

```console
$ ls /usr/local/include/ImageMagick-7
Magick++
Magick++.h
MagickCore
MagickWand
$ ls /usr/local/lib | grep -E '^libMagick.*\.so$'
libMagick++-7.Q16HDRI.so
libMagickCore-7.Q16HDRI.so
libMagickWand-7.Q16HDRI.so
```

次のページで、Magick++ の使い方を、動くプログラムで確かめる（[「Magick++: C++ から使う」](magickpp.md)）。
