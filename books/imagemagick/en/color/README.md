# Color

The settings related to the color of an image fall into three kinds: what coordinates represent a color, how many levels each color has, and how transparency is handled.

- Converting to grayscale, CMYK for printing, and making colors look the same everywhere involve color spaces and ICC profiles ([`-colorspace` / `-profile`: color spaces and profiles](colorspace.md)).
- Bit depth and the number of colors decide the size of the file and the smoothness of gradients ([`-depth` / `-colors` / `-dither`: bit depth and color reduction](depth.md)).
- When you turn a PNG logo into a JPEG, or place it on a white background, you have to decide how to handle transparency ([`-alpha` / `-background` / `-flatten`: handle transparency](alpha.md)).

In every case, the difference between the numbers for the colors an image holds and the format written to the file is at the center of the story.
