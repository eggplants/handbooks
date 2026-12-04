# `-show_frames` / `-show_packets`: look at frames and packets

Why does a cut made with stream copy not start at the position you specified? Why does the bitrate suddenly rise partway through a video? What you cannot learn from the information about the whole file or the streams, you can learn by looking at the frames and packets one by one.

## `-show_frames`: look at frames

`-show_frames` decodes the stream and displays information for each frame. There are many items, so choose with `-show_entries`.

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

Each line is one frame. From the left are whether it is a keyframe, the time, the size when compressed, and the frame type. If you specify `frame=` in `-show_entries`, frames are displayed even without writing `-show_frames`.

There are three frame types.

| Type | Meaning |
|---|---|
| `I` | A frame from which a complete picture can be restored on its own. Large |
| `P` | The difference from the previous frame |
| `B` | The difference from both the previous and the following frames. The smallest |

The output agrees: the I frame is 23556 bytes, P frames are around 14000 bytes, and B frames are around 10000 bytes. You can count the frames of each type as follows.

```console
$ ffprobe -v error -select_streams v:0 -show_entries frame=pict_type -of csv=p=0 input.mp4 | sort | uniq -c
    179 B
      2 I
    119 P
```

Of the 300 frames, only two are I frames. As seen in [Keyframes and `-c copy`: why cuts land in the wrong place](../time/keyframes.md), a cut made with stream copy can start only at these two positions.

## `-show_packets`: look at packets

`-show_packets` displays the packets in the container as they are, without decoding. Because it does not decode, it is faster than `-show_frames`.

```console
$ ffprobe -v error -select_streams v:0 -show_entries packet=pts_time,dts_time,size,flags -of csv=p=0 input.mp4 | head -6
0.000000,-0.066667,23556,K__
0.033333,-0.033333,14316,___
0.066667,0.000000,14448,___
0.133333,0.033333,13899,___
0.100000,0.066667,10345,___
0.166667,0.100000,13771,___
```

From the left are the time to display (PTS), the time to decode (DTS), the size, and the flags. The flag `K` marks a keyframe.

The PTS going back and forth, as in `0.066667`, `0.133333`, `0.100000`, is because of the B frames. A B frame is also a difference from a later frame, so the later frame has to be decoded first. For that reason, the packets in the file are arranged in decoding order, not display order. The DTS starts from a negative value for the same reason: to leave room for this reordering.

When you want to know only where the keyframes are, filter by the packet flag.

```console
$ ffprobe -v error -select_streams v:0 -show_entries packet=pts_time,flags -of csv=p=0 input.mp4 | grep K
0.000000,K__
8.333333,K__
```

## Count frames and packets

The container sometimes does not record the number of frames. With `-count_packets`, `ffprobe` actually reads the file and counts. The result goes into `nb_read_packets`.

```console
$ ffprobe -v error -select_streams v:0 -count_packets -show_entries stream=nb_read_packets -of default=nw=1:nk=1 input.mp4
300
```

`-count_frames` decodes and counts the frames. It gives an exact number that excludes broken packets, but it is slower because it decodes.

## `-read_intervals`: read only part of the file

Displaying every frame of a long video takes time and produces a huge output. Limit the range to read with `-read_intervals`. The part before `%` is the start and the part after is the end, and with a `+` it becomes a length from the start.

```console
$ ffprobe -v error -select_streams v:0 -read_intervals "%+1" -show_entries frame=pts_time,pict_type -of csv=p=0 input.mp4 | tail -3
0.866667,B
0.900000,P
0.933333,P
```

`%+1` is 1 second from the start. Write `30%+5` and it reads 5 seconds starting at the 30-second mark. The start position is adjusted to a keyframe that precedes the specified time.

## See how the bitrate changes

If you total the packet sizes for each second, you can see where the bitrate rises. Tally them with `awk`.

```console
$ ffprobe -v error -select_streams v:0 -show_entries packet=pts_time,size -of csv=p=0 input.mp4 | awk -F, '{ s[int($1)] += $2 } END { for (t = 0; t < 10; t++) printf "%d s: %d kbit\n", t, s[t] * 8 / 1000 }'
0 s: 3071 kbit
1 s: 3072 kbit
2 s: 3305 kbit
3 s: 3221 kbit
4 s: 2919 kbit
5 s: 2999 kbit
6 s: 3359 kbit
7 s: 3172 kbit
8 s: 3057 kbit
9 s: 3014 kbit
```

The example video has a steady amount of motion throughout, so every second is around 3000 kilobits. In a real video, it grows at scene changes and where there is a lot of motion.
