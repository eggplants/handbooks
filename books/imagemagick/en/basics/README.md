# Basic usage

Most work with images falls into four operations: inspecting the size and format of an image, converting it to another format, changing its size, and applying the same operation to several files.

A `magick` command lists the input file, the options that describe the processing, and the output file, in that order.

```console
$ magick INPUT-FILE [OPTIONS...] OUTPUT-FILE
```

The format of the output is decided by the extension in its file name, and the format of the input is decided by the contents of the file, not its extension. For the processing, you list an option and its value, such as `-resize 50%`. If you give none, the command only converts the format.

The subcommands differ in whether they write an output file. `magick identify` writes no output file and just displays information, and `magick mogrify` writes no output file and rewrites the input files instead. Converting a format is the smallest form, with no processing options.
