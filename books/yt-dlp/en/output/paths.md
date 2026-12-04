# `-P`: set separate locations for output and temporary files

If all you want is to change where files are saved, you can write the directory in the template. `-o '~/Videos/%(title)s.%(ext)s'` is enough, so why does `-P` exist separately? There are two reasons: you can specify the shape of the name and the location separately, and you can put the temporary files of a download in a different place.

## Specify the destination

If you pass a directory to `-P` (`--paths`), the path determined by the template is placed under it.

```console
$ yt-dlp -q -f 18 -P ~/Videos 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
$ ls ~/Videos
Caminandes 3： Llamigos [SkVqJ1SGeL0].mp4
```

If you put `-P ~/Videos` in the configuration file, files are saved to the same place wherever you run the command. You can then change only the shape of the name with `-o` on the command line. If the location and the name are in one template, you have to rewrite the location every time you change the name.

**When the `-o` template is an absolute path, `-P` is ignored.**

## Temporary files and locations by kind

If you put the name of a kind and `:` at the start of the `-P` value, it becomes the location for files of that kind.

![Temporary files are written to temp and move to home when finished. Thumbnails are placed in a separate directory under home](../images/paths.svg)

| Kind | What goes there |
|---|---|
| `home` | Finished files. The same as `-P` without a kind |
| `temp` | Files being downloaded and files before merging |
| `subtitle`, `thumbnail`, and so on | Files of that kind. You can use the same names as the kinds you can attach to `-o` |

If you specify `temp`, all the work is done there, and only the finished files are moved to `home`.

```console
$ yt-dlp -q -f 18 --write-thumbnail -P ~/Videos -P temp:~/tmp -P thumbnail:thumbs 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
$ find Videos tmp -type f
Videos/Caminandes 3： Llamigos [SkVqJ1SGeL0].mp4
Videos/thumbs/Caminandes 3： Llamigos [SkVqJ1SGeL0].webp
```

Nothing is left in `tmp` afterward. A relative path such as `thumbnail:thumbs` is treated as relative to `home`.

If you keep `temp` separate, only finished files appear in the destination. When a media server watches the destination or it is synced, this keeps half-written files from being picked up. If the destination is a slow disk or a directory across a network, putting `temp` on a fast local disk speeds up merging.

## Configuration files in the destination

yt-dlp reads `yt-dlp.conf` in the `home` directory as a configuration file. Without `-P`, the current directory is `home`, so the `yt-dlp.conf` in the current directory is read. You can keep different settings in different directories, but a file can also be read unintentionally, so check how this works in [Configuration files](../config/README.md).
