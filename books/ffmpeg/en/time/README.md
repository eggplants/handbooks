# Cutting and joining by time

Of an hour-long recording, you need only five minutes from the middle. Or you want to combine a recording that was split into three files into one. The most common video-processing job is this kind of cutting and pasting along the time axis.

`ffmpeg` handles every packet with a timestamp attached. Cutting out a range means writing to the output only the packets whose timestamps fall inside the range, and joining means shifting the timestamps of the second file so that they continue from the end of the first, and writing them out. Either operation can sometimes be done without re-encoding.

There is, however, a constraint on where you can cut. Video compression uses differences from the frames before and after, so playback cannot start from just any point. If you cut with stream copy without knowing this constraint, you get a video that starts somewhere other than the position you specified.
