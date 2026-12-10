# Environment variables

With environment variables, you can change how ImageMagick behaves without rewriting the command. You can set where configuration files are searched for, resource limits, the precision of displayed numbers, and more. If you write them together at the top of a script or in a service's settings, you do not have to change the commands on the calling side.

## Resource limits

Resource limits can be set with environment variables that start with `MAGICK_` and end with `_LIMIT`. You can see the current limits with `magick -list resource`.

```console
$ magick -list resource
Resource limits:
  Width: 36.0288PP
  Height: 36.0288PP
  Area: 63.7291GP
  List length: unlimited
  Memory: 14.8381GiB
  Map: 29.6762GiB
  Disk: unlimited
  File: 393216
  Thread: 7
  Throttle: 0
  Time: unlimited
```

When you set nothing, the limits come from the state of the machine. In the 7.1.2-36 source, `memory` is the amount of installed memory, `map` is twice that, and `area` is four times that number (counted as pixels). `thread` is the number of threads that can run in parallel (the number of threads OpenMP can use, minus 1 to leave a core for the OS, and 1 if there is only one), and `file` is three quarters of the number of files you may keep open. `disk` and `time` are unlimited unless you set them. The numbers above are from the execution environment of this book, and you will see different values on your machine.

We lower the memory and thread limits with environment variables.

```console
$ MAGICK_THREAD_LIMIT=1 MAGICK_MEMORY_LIMIT=64MiB magick -list resource | grep -E 'Memory|Thread'
  Memory: 64MiB
  Thread: 1
```

If you set the width limit to 100 pixels, `scene.png`, at 320 pixels, can no longer be read.

```console
$ env MAGICK_WIDTH_LIMIT=100 magick scene.png out.png
magick: Image width exceeds user limit in IHDR `scene.png' @ warning/png.c/MagickPNGWarningHandler/1534.
magick: Invalid IHDR data `scene.png' @ error/png.c/MagickPNGError/1308.
```

The relationship among environment variables, `-limit` on the command line, and `policy.xml` is as follows.

```console
$ MAGICK_THREAD_LIMIT=1 magick -list resource | grep Thread
  Thread: 1
$ MAGICK_THREAD_LIMIT=1 magick -limit thread 4 xc: -list resource null: | grep Thread
  Thread: 4
```

The number of threads set to 1 with the environment variable became 4 with `-limit thread 4` on the command line. **`-limit` on the command line takes priority over the environment variable.** Neither, however, can exceed the limits in `policy.xml` ([`policy.xml`: decide what to allow](policy.md)). The official documentation also says that limits can make the security policy stricter but cannot loosen it.

```console
$ mkdir strict
$ printf '<policymap>\n  <policy domain="resource" name="width" value="256"/>\n</policymap>\n' > strict/policy.xml
$ MAGICK_CONFIGURE_PATH=$PWD/strict MAGICK_WIDTH_LIMIT=1KP magick -list resource | grep Width
  Width: 256P
```

Even though we specified 1000 pixels with the environment variable, the width stays at the 256 pixels of `policy.xml`.

The resource environment variables correspond to the `-limit` names and the `name` in `policy.xml` as follows. For values, memory, disk, and map use SI prefixes such as `100MB`, and width, height, and area use pixel prefixes such as `100MP`.

| Environment variable | Name in `-limit` and `policy.xml` | Meaning |
|---|---|---|
| `MAGICK_WIDTH_LIMIT` | `width` | Upper limit on image width |
| `MAGICK_HEIGHT_LIMIT` | `height` | Upper limit on image height |
| `MAGICK_AREA_LIMIT` | `area` | Upper limit on width × height of an image kept in the pixel cache memory |
| `MAGICK_MEMORY_LIMIT` | `memory` | Amount of heap memory allocated to the pixel cache |
| `MAGICK_MAP_LIMIT` | `map` | Amount of memory map allocated to the pixel cache |
| `MAGICK_DISK_LIMIT` | `disk` | Amount of disk used by the pixel cache |
| `MAGICK_FILE_LIMIT` | `file` | Number of pixel cache files kept open |
| `MAGICK_LIST_LENGTH_LIMIT` | `list-length` | Length of the image list |
| `MAGICK_THREAD_LIMIT` | `thread` | Number of threads run in parallel |
| `MAGICK_THROTTLE_LIMIT` | `throttle` | Time to yield the CPU (milliseconds) |
| `MAGICK_TIME_LIMIT` | `time` | Time allowed for processing (seconds) |

How these limits work in actual processing is checked in [`-limit`: set limits on memory and disk](../performance/limits.md).

## Location of configuration files

| Environment variable | Meaning |
|---|---|
| `MAGICK_CONFIGURE_PATH` | Directories in which to search for configuration files (`.xml`). You can write several, separated by `:`. They are searched before the others |
| `MAGICK_HOME` | The top-level directory of an ImageMagick that has been built but not installed |
| `XDG_CONFIG_HOME` | If it exists, `$XDG_CONFIG_HOME/ImageMagick` is also searched (not `XDG_CACHE_HOME`) |
| `HOME` | If it exists, `$HOME/.config/ImageMagick` is also searched |
| `MAGICK_CODER_MODULE_PATH` | Directories in which to search for modules that implement formats |
| `MAGICK_FILTER_MODULE_PATH` | Directories in which to search for the filter modules called with `-process` |
| `MAGICK_FONT_PATH` | Directories in which to search for font files |

The search order is in [Configuration files](README.md).

## Display and temporary files

`MAGICK_PRECISION` sets the number of significant digits when it prints numbers. It works the same as `-precision` on the command line.

```console
$ magick xc: -format '%[fx:1/3]\n' info:
0.333333
$ MAGICK_PRECISION=3 magick xc: -format '%[fx:1/3]\n' info:
0.333
$ magick -precision 3 xc: -format '%[fx:1/3]\n' info:
0.333
```

`MAGICK_TEMPORARY_PATH` sets the directory for the temporary files used when the pixel cache uses the disk. By default, the system's temporary directory is used. Where the temporary files go when you process a large image is checked in [`-limit`: set limits on memory and disk](../performance/limits.md).

The official documentation lists the following environment variables as well. This book has not verified their behavior.

| Environment variable | Meaning |
|---|---|
| `MAGICK_DEBUG` | Same as `-debug`. Sets the debug output |
| `MAGICK_DATE_PRECISION` | The maximum number of characters when displaying dates and times |
| `MAGICK_OCL_DEVICE` | If set to `off`, stops OpenCL acceleration |
| `MAGICK_SHRED_PASSES` | The number of times to overwrite a temporary file with zeros or random numbers before deleting it |
| `MAGICK_SYNCHRONIZE` | If `true`, synchronizes each write to the disk cache |
| `SOURCE_DATE_EPOCH` | A UNIX time that fixes the date and time, for builds in a pipeline |
| `LD_LIBRARY_PATH` | The path in which to search for the shared libraries of ImageMagick |
| `MAGICK_ERRORMODE` | How to handle errors (Windows only) |
