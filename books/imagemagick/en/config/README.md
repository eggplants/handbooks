# Configuration files

Part of ImageMagick's behavior is decided by XML configuration files. The steps for calling external programs, the color names you can use, the list of fonts, and the rules for what to allow are all written in configuration files.

```console
$ magick -list configure | grep -E '^(CONFIGURE_PATH|SHARE_PATH|PREFIX)'
CONFIGURE_PATH        /usr/local/etc/ImageMagick-7/
PREFIX                /usr/local
SHARE_PATH            /usr/local/share/ImageMagick-7
$ ls /usr/local/etc/ImageMagick-7
colors.xml
delegates.xml
log.xml
mime.xml
policy.xml
quantization-table.xml
thresholds.xml
type-apple.xml
type-dejavu.xml
type-ghostscript.xml
type-urw-base35-type1.xml
type-urw-base35.xml
type-windows.xml
type.xml
```

In this environment, the configuration files are in `/usr/local/etc/ImageMagick-7`. The location changes with how you installed ImageMagick. The `CONFIGURE_PATH` in `magick -list configure` is that location. Here are the main files and the commands for viewing their contents.

| File | Contents | Command to see the contents |
|---|---|---|
| `policy.xml` | Rules for what to allow, and resource limits | `magick -list policy` |
| `delegates.xml` | External programs used for converting formats (Ghostscript and others) | `magick -list delegate` |
| `colors.xml` | Color names | `magick -list color` |
| `type.xml` and `type-*.xml` | Font definitions | `magick -list font` |
| `mime.xml` | The mapping between MIME types and the leading bytes of files | `magick -list mime` |
| `thresholds.xml` | Tables of thresholds for ordered dithering | `magick -list threshold` |
| `log.xml` | Where the `-debug` log goes and its format | `magick -list log` |
| `quantization-table.xml` | JPEG quantization tables | None |

`magick -list list` lists all the kinds you can pass to `-list`. It includes lists other than configuration files, and this version has 83 of them.

```console
$ magick -list list | wc -w
83
```

## The order in which configuration files are searched

If configuration files of the same name exist in several places, all the ones found are read. On Linux and Unix the search order is as follows (according to the official documentation).

1. `$MAGICK_CONFIGURE_PATH` (you can write several, separated by `:`)
2. `$PREFIX/etc/ImageMagick-7`
3. `$PREFIX/share/ImageMagick-7`
4. `$XDG_CACHE_HOME/ImageMagick`
5. `$HOME/.config/ImageMagick`
6. `etc/ImageMagick` at the location of the executable

For `policy.xml`, the order in which files are read decides which rule takes precedence. If several rules decide the same item, the one read later wins. How to check this is on the next page.

The two pages of this chapter cover the following.

- Decide what to allow ([`policy.xml`: decide what to allow](policy.md)).
- Set the location of configuration files and resource limits with environment variables ([Environment variables](environment.md)).
