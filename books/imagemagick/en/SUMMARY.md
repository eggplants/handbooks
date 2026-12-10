# Summary

- [Introduction](README.md)

## Part 1: Getting started

- [Overview](intro/README.md)
  - [What ImageMagick is](intro/what-is-imagemagick.md)
  - [Operating environment](intro/requirements.md)
  - [Installing ImageMagick](intro/install.md)
- [Basic usage](basics/README.md)
  - [`magick identify`: show information about an image](basics/identify.md)
  - [`magick`: convert formats](basics/convert.md)
  - [`-resize`: change the size](basics/resize.md)
  - [`magick mogrify`: process many images at once](basics/mogrify.md)

## Part 2: Thinking in command lines

- [How the command line works](cli/README.md)
  - [Input and output file names](cli/filenames.md)
  - [Option order: settings and operations](cli/order.md)
  - [The image list and parentheses](cli/image-list.md)
  - [`-format`: extract information with percent escapes](cli/escapes.md)
  - [Writing geometry](cli/geometry.md)
  - [Writing colors](cli/colors.md)

## Part 3: Editing images

- [Size and shape](geometry/README.md)
  - [`-filter` / `-thumbnail` / `-sample`: choose the quality and speed of shrinking](geometry/resize.md)
  - [`-crop` / `-trim` / `+repage`: crop an image](geometry/crop.md)
  - [`-rotate` / `-flip` / `-flop`: rotate and mirror](geometry/rotate.md)
  - [`-extent` / `-border` / `-gravity`: canvas and margins](geometry/canvas.md)
- [Color](color/README.md)
  - [`-colorspace` / `-profile`: color spaces and profiles](color/colorspace.md)
  - [`-depth` / `-colors` / `-dither`: bit depth and color reduction](color/depth.md)
  - [`-alpha` / `-background` / `-flatten`: handle transparency](color/alpha.md)
- [Adjusting image quality](adjust/README.md)
  - [`-level` / `-gamma` / `-brightness-contrast`: brightness and contrast](adjust/levels.md)
  - [`-blur` / `-sharpen` / `-unsharp`: blurring and sharpening](adjust/blur-sharpen.md)
  - [`-channel` / `-evaluate` / `-fx`: channels and expressions](adjust/channels.md)
- [Drawing and text](draw/README.md)
  - [`-draw`: draw shapes](draw/shapes.md)
  - [`-font` / `-pointsize`: choose a font](draw/fonts.md)
  - [`-annotate` / `label:` / `caption:`: draw text](draw/text.md)
  - [`gradient:` / `xc:` / `pattern:`: generate images](draw/generate.md)
- [Compositing](compose/README.md)
  - [`-composite` / `-compose`: overlay images](compose/composite.md)
  - [`-append` / `+append`: line up images](compose/append.md)
  - [`magick montage`: make a contact sheet](compose/montage.md)
- [Animation and multi-page files](frames/README.md)
  - [`-delay` / `-loop` / `-layers`: make an animated GIF](frames/animated-gif.md)
  - [Read PDF and SVG](frames/pdf-svg.md)
- [Format-specific settings](formats/README.md)
  - [JPEG](formats/jpeg.md)
  - [PNG](formats/png.md)
  - [WebP and AVIF](formats/webp-avif.md)
- [Metadata and comparison](meta/README.md)
  - [EXIF and orientation](meta/exif.md)
  - [`magick compare`: measure the difference between images](meta/compare.md)

## Part 4: Configuration and operation

- [Configuration files](config/README.md)
  - [`policy.xml`: decide what to allow](config/policy.md)
  - [Environment variables](config/environment.md)
- [Speed and resources](performance/README.md)
  - [`-limit`: set limits on memory and disk](performance/limits.md)
  - [Process large images quickly](performance/large-images.md)
- [Use ImageMagick from programs](api/README.md)
  - [Magick++: use it from C++](api/magickpp.md)

## Part 5: Recipes

- [Recipes](recipes/README.md)
  - [Prepare photos for a blog](recipes/blog-photos.md)
  - [Make thumbnails in bulk](recipes/thumbnails.md)
  - [Add a shadow and margin to a screenshot](recipes/screenshot.md)
  - [Make an OGP image with text](recipes/ogp.md)

## Appendix

- [Option categories](appendix/options.md)
- [`-compose` operators](appendix/compose.md)
- [Migrating from ImageMagick 6](appendix/migration.md)
- [Sample images](appendix/samples.md)
- [Reading error messages](appendix/errors.md)
