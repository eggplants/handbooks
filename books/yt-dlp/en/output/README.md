# Output location and file names

Keep downloading, and files named `TITLE [ID].EXT` pile up in the current directory. You want a separate directory for each uploader. You want the date at the start of each name so that the files line up by date. You want playlist items numbered in playlist order. You do not have to tidy up by hand after the download: yt-dlp decides where each file goes and what it is called with two options.

![The "%(...)s" parts of the output template are replaced with video information and become the file path](../images/template-parts.svg)

`-o` decides the shape of the name. Parts such as `%(title)s` are replaced with information about the video. This string is called an output template. If the template contains `/`, directories are created too.

`-P` decides the location. The relative path determined by the template is placed under the `-P` directory.

```console
$ yt-dlp --print filename -o '%(uploader)s/%(upload_date>%Y-%m-%d)s %(title)s.%(ext)s' 'https://www.youtube.com/watch?v=SkVqJ1SGeL0'
Blender/2016-01-30 Caminandes 3： Llamigos.webm
```

`--print filename` shows only the resulting file name, without downloading. When you write a template, check the result with this first.

The default template is `%(title)s [%(id)s].%(ext)s`, and without `-P` the file goes in the current directory.
