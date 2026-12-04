# Inspecting files in detail with `ffprobe`

A folder holds a hundred videos, and you want to pick out only the 4K ones. You want to check with a script that a converted result has the resolution you specified. The display seen in [`ffprobe`: inspect the contents of a file](../basics/probe.md) is meant for people to read and does not suit such uses, because the shape of a line differs by stream type and the order of the items is not fixed.

`ffprobe` has another way of being used: you specify the items you want by name and have it print them in a format that programs can easily read. The examples in this book so far have used it repeatedly to check results.

![File-wide information, per-stream information, compressed packets, and decoded frames are each shown with their own option](../images/ffprobe-sections.svg)

The information `ffprobe` shows is divided into four levels.

- `-show_format`: the whole file. The container format, length, size, and tags
- `-show_streams`: each stream. The codec, resolution, frame rate, and sample rate
- `-show_packets`: each packet. The time and size of each unit while still compressed
- `-show_frames`: each frame. The type and time of each decoded picture

The first two only read the headers of the file, so they finish in an instant. The last two read the file to the end, so they take time on a long video.

```console
$ ffprobe -v error -show_format input.mp4
[FORMAT]
filename=input.mp4
nb_streams=2
nb_programs=0
nb_stream_groups=0
format_name=mov,mp4,m4a,3gp,3g2,mj2
format_long_name=QuickTime / MOV
start_time=0.000000
duration=10.000000
size=4069123
bit_rate=3255298
probe_score=100
TAG:major_brand=isom
TAG:minor_version=512
TAG:compatible_brands=isomiso2avc1mp41
TAG:encoder=Lavf63.16.100
[/FORMAT]
```

The part between `[FORMAT]` and `[/FORMAT]` is one group. With `-show_streams`, as many `[STREAM]` groups appear as there are streams. There are dozens of items, so you will usually choose only the ones you need with the method on the next page.
