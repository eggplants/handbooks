# Overview

When you run `magick scene.png -resize 50% small.jpg`, ImageMagick does three jobs in order. It reads the file into pixels in memory, applies the settings and operations you gave it from left to right, and finally writes the result in the format that the output file name indicates.

![How ImageMagick processes a command: it reads the input file, applies settings and operations to the image list, and writes the output file](../images/command-flow.svg)

The format matters only when reading and when writing. Once loaded, PNG, JPEG, and PDF are all treated as the same arrangement of pixels. These three stages stay the same whether the command only converts the format or stacks twenty operations.

How to write the reading stage is in [Input and output file names](../cli/filenames.md) in Part 2. The processing is covered in the chapters of Part 3, and the per-format settings for the writing stage are in [Format-specific settings](../formats/README.md), also in Part 3.
