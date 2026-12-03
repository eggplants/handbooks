# `ffmpeg` とはなにか

FFmpeg は動画や音声を変換、加工するためのライブラリとコマンドラインツールをまとめたソフトウェアである。FFmpeg プロジェクトが開発していて、ソースコードは <https://git.ffmpeg.org/ffmpeg.git> で公開されている。開発は <https://code.ffmpeg.org/FFmpeg/FFmpeg> とメーリングリストで進められている。大部分が C で書かれ、速度が必要なところにはアセンブリが使われている。

名前の使い分けを先に決めておく。プロジェクトとソフトウェア全体を指すときは FFmpeg と書き、コマンドを指すときは `ffmpeg` と書く。

## 三つのコマンドとライブラリ

FFmpeg に含まれるコマンドは三つある。

| コマンド | 役割 |
|---|---|
| `ffmpeg` | ファイルやストリームを読み、変換して書き出す |
| `ffprobe` | ファイルの中身を調べて表示する |
| `ffplay` | 窓を開いて再生する |

三つとも、同じライブラリの上に作られている。コーデックを実装する libavcodec、コンテナとプロトコルを実装する libavformat、フィルターを実装する libavfilter などである。`ffmpeg` で読めるファイルは `ffprobe` でも調べられ、`ffplay` でも再生できる。

## 変換の流れ

`ffmpeg` がどんな変換をするときも、内部では同じ五種類の部品を順につないでいる。

![入力を demuxer がストリームに分け、decoder が展開し、filter が加工し、encoder が圧縮し、muxer が出力にまとめる](../images/pipeline.svg)

1. demuxer が入力のコンテナを読み、ストリームごとのパケットに分ける。パケットは圧縮されたままのデータである。
2. decoder がパケットを展開して、フレームにする。フレームは映像なら一枚の画像、音声なら一定数のサンプルである。
3. filter がフレームを加工する。大きさを変える、文字を重ねる、音量を変えるといった処理がここに入る。
4. encoder がフレームを圧縮して、パケットに戻す。
5. muxer がパケットを出力のコンテナに書き込む。

本書に出てくるオプションは、ほとんどがこの五つのどれかに対する指定である。`-c:v libx264` は encoder を選び、`-vf scale=640:-2` は filter を足し、`-f mp4` は muxer を選ぶ。オプションがどの部品にかかるのかを意識すると、長いコマンドも読みやすくなる。

## ライセンス

FFmpeg のライセンスは LGPL 2.1 以降である。ただし、一部のフィルターと、libx264 や libx265 のような GPL の外部ライブラリを有効にしてビルドすると、全体が GPL になる。配布されている実行ファイルの多くは、libx264 を含むので GPL である。

手元の `ffmpeg` のライセンスは `-L` で表示できる。本書の実行例に使った `ffmpeg` では次のようになる。

```console
$ ffmpeg -hide_banner -L
ffmpeg is free software; you can redistribute it and/or modify
it under the terms of the GNU General Public License as published by
the Free Software Foundation; either version 3 of the License, or
(at your option) any later version.

ffmpeg is distributed in the hope that it will be useful,
but WITHOUT ANY WARRANTY; without even the implied warranty of
MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
GNU General Public License for more details.

You should have received a copy of the GNU General Public License
along with ffmpeg.  If not, see <http://www.gnu.org/licenses/>.
```

自分で使うだけなら、この違いを気にする必要はない。`ffmpeg` を製品に組み込んで配布するときには、ビルドの設定とライセンスを確かめることになる。
