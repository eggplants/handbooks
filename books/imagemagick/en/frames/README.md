# Animation and multi-page files

ImageMagick treats formats that hold several images in one file as an image list. A frame of an animated GIF and a page of a PDF are each one image in the list.

- Line up frames to make an animated GIF. There are also rules for processing it after you make it ([`-delay` / `-loop` / `-layers`: make an animated GIF](animated-gif.md)).
- Read a vector format such as PDF or SVG as an image ([Read PDF and SVG](pdf-svg.md)).

Reading a PDF requires Ghostscript, and reading an SVG requires the SVG rendering support built into your build ([Operating environment](../intro/requirements.md)).
