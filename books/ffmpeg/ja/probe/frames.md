# `-show_frames` / `-show_packets`: フレームとパケットを見る

ストリームコピーで切り出すと、なぜ指定した位置から始まらないのか。動画の途中で、なぜ急にビットレートが上がるのか。ファイル全体やストリームの情報を見ても分からないことは、フレームやパケットの一つ一つを見ると分かる。

## `-show_frames`: フレームを見る

`-show_frames` は、ストリームをデコードして、フレームごとの情報を表示する。項目が多いので、`-show_entries` で選ぶ。

```console
$ ffprobe -v error -select_streams v:0 -show_entries frame=key_frame,pts_time,pkt_size,pict_type -of csv=p=0 input.mp4 | head -8
1,0.000000,23556,I
0,0.033333,14316,P
0,0.066667,14448,P
0,0.100000,10345,B
0,0.133333,13899,P
0,0.166667,13771,P
0,0.200000,10438,B
0,0.233333,14718,P
```

一行が一フレームで、左からキーフレームかどうか、時刻、圧縮されたときの大きさ、フレームの種類である。`-show_entries` で `frame=` を指定すれば、`-show_frames` を書かなくてもフレームが表示される。

フレームの種類は三つある。

| 種類 | 内容 |
|---|---|
| `I` | それだけで一枚の絵を復元できるフレーム。大きい |
| `P` | 前のフレームとの差分 |
| `B` | 前と後ろの両方のフレームとの差分。いちばん小さい |

出力でも、I フレームが 23556 バイト、P フレームが 14000 バイト前後、B フレームが 10000 バイト前後になっている。種類ごとの数は次のように数えられる。

```console
$ ffprobe -v error -select_streams v:0 -show_entries frame=pict_type -of csv=p=0 input.mp4 | sort | uniq -c
    179 B
      2 I
    119 P
```

300 フレームのうち、I フレームは二つだけである。[「キーフレームと `-c copy`: 切り口がずれる理由」](../time/keyframes.md)で見たとおり、ストリームコピーで切り出せるのは、この二つの位置からに限られる。

## `-show_packets`: パケットを見る

`-show_packets` は、デコードせずに、コンテナに入っているパケットをそのまま表示する。デコードしないぶん、`-show_frames` より速い。

```console
$ ffprobe -v error -select_streams v:0 -show_entries packet=pts_time,dts_time,size,flags -of csv=p=0 input.mp4 | head -6
0.000000,-0.066667,23556,K__
0.033333,-0.033333,14316,___
0.066667,0.000000,14448,___
0.133333,0.033333,13899,___
0.100000,0.066667,10345,___
0.166667,0.100000,13771,___
```

左から、表示する時刻（PTS）、デコードする時刻（DTS）、大きさ、印である。印の `K` がキーフレームを表す。

PTS が `0.066667`、`0.133333`、`0.100000` と前後しているのは、B フレームがあるためである。B フレームは後ろのフレームとの差分でもあるので、後ろのフレームを先にデコードしておかなければならない。そのため、ファイルの中では表示する順ではなく、デコードする順にパケットが並んでいる。DTS が負の値から始まっているのも、この並べ替えの余裕を取るためである。

キーフレームの位置だけを知りたいときは、パケットの印で絞り込む。

```console
$ ffprobe -v error -select_streams v:0 -show_entries packet=pts_time,flags -of csv=p=0 input.mp4 | grep K
0.000000,K__
8.333333,K__
```

## 数だけを数える

フレームの数は、コンテナが記録していないことがある。`-count_packets` を付けると、`ffprobe` が実際に読んで数える。結果は `nb_read_packets` に入る。

```console
$ ffprobe -v error -select_streams v:0 -count_packets -show_entries stream=nb_read_packets -of default=nw=1:nk=1 input.mp4
300
```

`-count_frames` は、デコードしてフレームを数える。壊れたパケットを除いた正確な数が分かるが、デコードするぶん遅い。

## `-read_intervals`: 一部だけを読む

長い動画のフレームをすべて表示すると、時間がかかるうえに出力も膨大になる。`-read_intervals` で、読む範囲を限る。`%` の前が開始、後ろが終了で、`+` を付けると開始からの長さになる。

```console
$ ffprobe -v error -select_streams v:0 -read_intervals "%+1" -show_entries frame=pts_time,pict_type -of csv=p=0 input.mp4 | tail -3
0.866667,B
0.900000,P
0.933333,P
```

`%+1` は、先頭から 1 秒ぶんである。`30%+5` と書けば、30 秒めから 5 秒ぶんを読む。開始の位置は指定した時刻より前にあるキーフレームに合わせられる。

## ビットレートの変化を見る

パケットの大きさを 1 秒ごとに合計すると、ビットレートがどこで上がっているかが分かる。`awk` で集計する。

```console
$ ffprobe -v error -select_streams v:0 -show_entries packet=pts_time,size -of csv=p=0 input.mp4 | awk -F, '{ s[int($1)] += $2 } END { for (t = 0; t < 10; t++) printf "%d 秒: %d kbit\n", t, s[t] * 8 / 1000 }'
0 秒: 3071 kbit
1 秒: 3072 kbit
2 秒: 3305 kbit
3 秒: 3221 kbit
4 秒: 2919 kbit
5 秒: 2999 kbit
6 秒: 3359 kbit
7 秒: 3172 kbit
8 秒: 3057 kbit
9 秒: 3014 kbit
```

例の映像は一定の動きが続くので、どの 1 秒も 3000 キロビット前後でそろっている。実際の動画では、場面が切り替わるところや、動きの激しいところで大きくなる。
