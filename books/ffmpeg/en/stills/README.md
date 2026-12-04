# Images and image sequences

A video is a series of images in order, and `ffmpeg` can handle that relationship directly. Reading a video and writing out images, and arranging images into a video, can both be done just by using image file names for the output or the input.

When it handles images, `ffmpeg` treats a single image as "a video with just one frame". It treats a numbered sequence of images as a video in which the frames follow the order of the numbers in the file names. That is why options used in the earlier chapters, such as `-ss`, `-vf`, and `-r`, work the same way on images.

You express numbered file names by writing the number part as something like `%03d`. `%03d` is a number zero-padded to three digits, and `frame%03d.png` refers to the series of files `frame001.png`, `frame002.png`, and so on.

This chapter also covers GIF. A GIF is a kind of video, but the colors it can use are limited to 256, so making a good-looking one takes some extra work.
