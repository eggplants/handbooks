# Summary

- [Introduction](README.md)

## Part 1: Getting started

- [Overview](intro/README.md)
  - [What `ffmpeg` is](intro/what.md)
  - [System requirements](intro/requirements.md)
  - [Installing `ffmpeg`](intro/install.md)
- [Basic usage](basics/README.md)
  - [`ffmpeg -i`: convert formats](basics/convert.md)
  - [`ffprobe`: inspect the contents of a file](basics/probe.md)
  - [`-c copy`: repackage without re-encoding](basics/copy.md)
  - [`-f lavfi`: generate test video and audio](basics/lavfi.md)
  - [`-hide_banner` / `-loglevel` / `-stats`: read the log and progress output](basics/log.md)

## Part 2: Usage

- [Building a command line](cli/README.md)
  - [Stream specifiers: reading the `:v` in `-c:v`](cli/specifiers.md)
  - [`-map`: choose the streams for the output](cli/map.md)
  - [`-codecs` / `-formats` / `-h`: find out which features are available](cli/help.md)
- [Cutting and joining by time](time/README.md)
  - [`-ss` / `-t` / `-to`: cut out a range](time/trim.md)
  - [Keyframes and `-c copy`: why cuts land in the wrong place](time/keyframes.md)
  - [`concat`: join multiple files](time/concat.md)
- [Encoding video](video/README.md)
  - [`libx264` / `libx265`: set quality with `-crf` and `-preset`](video/x264.md)
  - [`-b:v` / `-pass`: specify the bitrate](video/bitrate.md)
  - [`libsvtav1` / `libvpx-vp9`: encode AV1 and VP9](video/av1.md)
  - [`-pix_fmt` / `-movflags +faststart`: make an MP4 that plays anywhere](video/compat.md)
  - [`-r` / `-fps_mode`: change the frame rate](video/fps.md)
  - [Hardware encoders](video/hardware.md)
- [Encoding audio](audio/README.md)
  - [`aac` / `libopus` / `libmp3lame`: choose a codec and bitrate](audio/codecs.md)
  - [`-ar` / `-ac`: change the sample rate and channel count](audio/resample.md)
  - [`volume` / `loudnorm`: even out the volume](audio/volume.md)
- [Filters](filters/README.md)
  - [`scale` / `crop` / `pad`: change the size](filters/scale.md)
  - [`-filter_complex`: connect multiple inputs and outputs](filters/complex.md)
  - [`overlay`: lay one video over another](filters/overlay.md)
  - [`drawtext` / `subtitles`: burn in text and subtitles](filters/text.md)
  - [`setpts` / `atempo`: change the speed](filters/speed.md)
- [Subtitles and metadata](meta/README.md)
  - [`-c:s`: add and extract subtitles](meta/subtitles.md)
  - [`-metadata` / `-map_metadata` / `-disposition`: rewrite tags](meta/metadata.md)
- [Images and image sequences](stills/README.md)
  - [`-frames:v` / `-update`: extract still images](stills/extract.md)
  - [`-framerate` / `-pattern_type`: make a video from numbered images](stills/sequence.md)
  - [`palettegen` / `paletteuse`: make a GIF](stills/gif.md)
- [Inspecting files in detail with `ffprobe`](probe/README.md)
  - [`-show_entries` / `-of`: extract only the fields you need](probe/entries.md)
  - [`-show_frames` / `-show_packets`: look at frames and packets](probe/frames.md)
- [`ffplay`: play to check](ffplay.md)

## Part 3: Recipes

- [Create an MP4 for the web](recipes/web-mp4.md)
- [Extract and replace audio](recipes/audio.md)
- [Create thumbnails and contact sheets](recipes/thumbnails.md)
- [`hstack` / `xstack`: arrange videos side by side](recipes/stack.md)
- [Split into HLS](recipes/hls.md)
- [Convert all the videos in a directory](recipes/batch.md)

## Appendix

- [Commonly used options](appendix/options.md)
- [Syntax for time, size, and color](appendix/syntax.md)
- [Environment variables](appendix/env.md)
