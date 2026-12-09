# `policy.xml`: decide what to allow

If you only convert images on your own machine, ImageMagick needs no restrictions. On a server that processes images uploaded by users, however, things are different. An image with absurd values written into its width and height can exhaust the memory. A file name starting with `@` can make the server read a file on the server. An external program such as Ghostscript can be called in a way nobody intended. To prevent such uses, you write what to allow in `policy.xml`.

![ImageMagick checks four things against the rules of policy.xml: file names, formats, external programs, and resources. If no rule forbids the operation, it runs, and if it is forbidden, it stops with an error](../images/policy-flow.svg)

## In the initial state, nothing is forbidden

7.1.2-36, built and installed from source, forbids nothing. The output of `magick -list policy` is empty, and `policy.xml` has only one active rule.

```console
$ magick -list policy | wc -l
0
$ grep -n '^  <policy ' /usr/local/etc/ImageMagick-7/policy.xml
83:  <policy domain="Undefined" rights="none"/>
```

This one line (`domain="Undefined"`) restricts nothing. The official documentation also says that ImageMagick is built to allow anything that is not forbidden, and that the initial state is open. This is a choice that assumes use in a closed environment such as a Docker container. If you receive untrusted images, you close it yourself.

## How to write rules

In `policy.xml` you line up `policy` elements. The following three are examples of forbidding things.

```xml
<policymap>
  <policy domain="coder" rights="none" pattern="{PDF,PS,EPS}"/>
  <policy domain="resource" name="width" value="256"/>
  <policy domain="path" rights="none" pattern="@*"/>
</policymap>
```

`domain` sets what the rule is about.

| `domain` | Target | How to write it |
|---|---|---|
| `resource` | Limits on width, height, memory, time, and so on | `name` and `value` |
| `coder` | Reading and writing of formats (such as PDF and PNG) | `pattern` and `rights` |
| `module` | Reading and writing of the components that implement formats | `pattern` and `rights` |
| `delegate` | Calling external programs | `pattern` and `rights` |
| `filter` | Extensions loaded with `-process` | `pattern` and `rights` |
| `path` | Patterns of file names | `pattern` and `rights` |
| `system` | The upper limit on memory requests, the size of profiles, and the handling of symbolic links | `name` and `value` |
| `cache` | The behavior of the pixel cache | `name` and `value` |

`pattern` is a pattern in which you can use `*` and `{PDF,PS}`. In `rights` you write the operations to allow. You use `read`, `write`, `read|write`, and `none`, and `none` allows nothing. **A format with only `rights="write"` can be written but cannot be read.** This is how you write it when you want to forbid reading and keep only writing.

`coder` is judged by the name of the format, and `module` by the name of the component that implements that format. On reading and writing, both are checked.

## Try it

Rewriting the `policy.xml` in `/usr/local/etc` requires administrator privileges. To just try things out, give the environment variable `MAGICK_CONFIGURE_PATH` another directory. ImageMagick searches that directory first and reads the `policy.xml` it finds there.

```console
$ mkdir strict
$ cat > strict/policy.xml <<'EOF'
<policymap>
  <policy domain="coder" rights="none" pattern="{PDF,PS,EPS}"/>
  <policy domain="resource" name="width" value="256"/>
  <policy domain="path" rights="none" pattern="@*"/>
</policymap>
EOF
$ export MAGICK_CONFIGURE_PATH=$PWD/strict
```

From here on, `magick` follows these rules. First, we try reading a PDF.

```console
$ printf '%%!PS\n/Helvetica findfont 20 scalefont setfont 10 10 moveto (x) show showpage\n' > t.ps
$ gs -q -dBATCH -dNOPAUSE -sDEVICE=pdfwrite -sOutputFile=t.pdf t.ps
$ magick 't.pdf[0]' page.png
magick: attempt to perform an operation not authorized by the security policy `PDF' @ error/constitute.c/IsCoderAuthorized/456.
```

It stopped with an error that contains the words `security policy`. `PDF` is the name of the format we forbade. The `path` rule stops file names that start with `@`.

```console
$ echo scene.png > list.txt
$ magick @list.txt out.png
magick: attempt to perform an operation not authorized by the security policy `@list.txt' @ error/blob.c/OpenBlob/3461.
```

The upper limit on width is 256 pixels. `scene.png`, at 320 pixels, cannot be read, and `logo.png`, at 128 pixels, can.

```console
$ magick scene.png out.png
magick: Image width exceeds user limit in IHDR `scene.png' @ warning/png.c/MagickPNGWarningHandler/1534.
magick: Invalid IHDR data `scene.png' @ error/png.c/MagickPNGError/1308.
$ magick logo.png out.png
```

**`-limit` cannot exceed the limits of `policy.xml`.** `-limit` is for making a limit stricter, not for loosening it.

```console
$ magick -limit width 1KP scene.png out.png
magick: Image width exceeds user limit in IHDR `scene.png' @ warning/png.c/MagickPNGWarningHandler/1534.
magick: Invalid IHDR data `scene.png' @ error/png.c/MagickPNGError/1308.
```

## Order: the later rule wins

When several rules apply to the same target, the rule written later wins. This lets you forbid broadly first and then allow only what you need. The following rules forbid every format and then allow only GIF, JPEG, PNG, and WebP.

```console
$ mkdir allow
$ cat > allow/policy.xml <<'EOF'
<policymap>
  <policy domain="module" rights="none" pattern="*"/>
  <policy domain="module" rights="read | write" pattern="{GIF,JPEG,PNG,WEBP}"/>
</policymap>
EOF
$ export MAGICK_CONFIGURE_PATH=$PWD/allow
$ magick scene.png out.jpg
$ magick scene.png out.tif
magick: attempt to perform an operation not authorized by the security policy `TIFF' @ error/static.c/RegisterStaticModule/240.
$ magick icon.svg out.png
magick: attempt to perform an operation not authorized by the security policy `SVG' @ error/static.c/RegisterStaticModule/240.
magick: delegate failed `'rsvg-convert' --dpi-x %x --dpi-y %y -o '%o' '%i'' @ error/delegate.c/InvokeDelegate/1998.
magick: attempt to perform an operation not authorized by the security policy `SVG' @ error/static.c/RegisterStaticModule/240.
magick: no decode delegate for this image format `SVG' @ error/constitute.c/ReadImageInternal/774.
$ magick -size 20x20 xc:red out.png
magick: no decode delegate for this image format `xc:red' @ error/constitute.c/ReadImageInternal/739.
```

Conversion between JPEG and PNG went through, while writing a TIFF and reading an SVG stopped. Making a solid-color image with `xc:` also stops, because `xc:` is treated as one of the formats too. When you write an allow list, actually check that the operations you need are not blocked.

If you swap the order, everything is forbidden, because the later forbidding `*` cancels what was allowed.

```console
$ mkdir reversed
$ cat > reversed/policy.xml <<'EOF'
<policymap>
  <policy domain="module" rights="read | write" pattern="{GIF,JPEG,PNG,WEBP}"/>
  <policy domain="module" rights="none" pattern="*"/>
</policymap>
EOF
$ env MAGICK_CONFIGURE_PATH=$PWD/reversed magick scene.png out.jpg
magick: attempt to perform an operation not authorized by the security policy `PNG' @ error/static.c/RegisterStaticModule/240.
magick: no decode delegate for this image format `scene.png' @ error/constitute.c/ReadImageInternal/739.
```

The same rule works when `policy.xml` exists in several places, in the order they are read. If you give `MAGICK_CONFIGURE_PATH` two directories and write different values for the same item, the value from the one read later is used.

```console
$ mkdir one two
$ printf '<policymap>\n  <policy domain="resource" name="thread" value="1"/>\n</policymap>\n' > one/policy.xml
$ printf '<policymap>\n  <policy domain="resource" name="thread" value="3"/>\n</policymap>\n' > two/policy.xml
$ MAGICK_CONFIGURE_PATH=$PWD/one:$PWD/two magick -list resource | grep Thread
  Thread: 3
$ MAGICK_CONFIGURE_PATH=$PWD/two:$PWD/one magick -list resource | grep Thread
  Thread: 1
```

`$HOME/.config/ImageMagick` is read after `MAGICK_CONFIGURE_PATH`. **A configuration in the user's home can override the system configuration.** In an environment where you cannot trust the user, arrange the environment the program runs in so that the configuration in the home directory has no effect.

## Check that it is in effect

`magick -list policy` shows the rules in effect now. In 7.1.2-36, however, only the rules that have a `name` (`resource`, `cache`, and `system`) are shown.

```console
$ unset MAGICK_CONFIGURE_PATH
$ MAGICK_CONFIGURE_PATH=$PWD/strict magick -list policy

Path: /home/alice/work/strict/policy.xml
  Policy: Resource
    name: width
    value: 256
```

We wrote three rules in `strict/policy.xml`, but only one, the `resource` rule, was shown. The `coder` and `path` rules are not shown even though they are in effect. For rules about formats and file names, read `policy.xml` directly or actually run a command to check.

## The four templates

Instead of writing one from scratch, you can use the four templates in the `config/` directory of the source. According to the official documentation, the templates have been provided since 7.1.1-16. When you install from source, pass one of `open`, `limited`, `secure`, and `websafe` to `./configure --with-security-policy=`. The environment of this book did not specify it, so it is `open`.

The resource limits are as follows. `open` sets none of them.

| `resource` item | `limited` | `secure` | `websafe` |
|---|---|---|---|
| `thread` (number of parallel threads) | 4 | 2 | 4 |
| `time` (seconds) | 240 | 120 | 30 |
| `memory` | 768MiB | 768MiB | 512MiB |
| `map` | 2GiB | 2GiB | 1024MiB |
| `area` | 32MP | 32MP | 32MP |
| `disk` | 2GiB | 2GiB | 2GiB |
| `list-length` (number of images) | 64 | 32 | 16 |
| `width`, `height` | 16KP | 8KP | 8KP |

What each template forbids is as follows.

| Target | `open` | `limited` | `secure` | `websafe` |
|---|---|---|---|---|
| MSL, URL, VIDEO (`module`) | Allowed | Forbidden | Forbidden | Forbidden |
| Reading MVG, PDF, PS, SVG, TXT, XPS | Allowed | Forbidden | Forbidden | Forbidden |
| File names starting with `@` or `\|`, `/etc/*` | Allowed | Forbidden | Forbidden | Forbidden |
| `-` (standard input and output) | Allowed | Allowed | Forbidden | Forbidden |
| External programs (`delegate`), `-process` (`filter`) | Allowed | Allowed | Forbidden | Forbidden |

From its name, `websafe` reads as if it limits formats to GIF, JPEG, and PNG only, but as the description in the template file says, it has no rule that limits formats. Writing TIFF and PDF also goes through. We use the `secure` template to check what stops.

```console
$ mkdir secure
$ cp policy-secure.xml secure/policy.xml
$ export MAGICK_CONFIGURE_PATH=$PWD/secure
$ magick scene.png -resize 50% half.png
$ magick scene.png png:- | wc -c
magick: attempt to perform an operation not authorized by the security policy `-' @ error/blob.c/OpenBlob/3461.
magick: WriteBlob Failed `-' @ error/png.c/MagickPNGError/1308.
0
$ magick -size 9000x9000 xc:white big.png
magick: width or height exceeds limit `white' (9000x9000) > (8000x8000) @ error/cache.c/OpenPixelCache/3922.
```

The conversion itself goes through. Writing to standard output stops, and `wc` counted 0. An image larger than 8000 pixels (`8KP`) also stops. The `K` in `8KP` stands for 1000.

## How to choose a template

Which one is appropriate depends on whether you can trust the images you receive. If you handle only trusted images, you can leave it at `open`. For images you receive from outside, start from `secure` and relax it just enough that the features you need are not blocked. After making a change, run commands to check both that the operations you need go through and that the operations you want to forbid are stopped.
