# Adjusting image quality

The operations that tidy the look of a photo can be sorted by three viewpoints: moving brightness and contrast, deciding how much to blur or tighten the outlines, and calculating values for each channel.

- To fix a dark or dull photo, set the range of brightness ([`-level` / `-gamma` / `-brightness-contrast`: brightness and contrast](levels.md)).
- To blur a background, or to tighten a photo that went soft when shrunk, use blurring and sharpening ([`-blur` / `-sharpen` / `-unsharp`: blurring and sharpening](blur-sharpen.md)).
- To remove only the red, or to calculate per channel, use `-channel`, `-evaluate`, and `-fx` ([`-channel` / `-evaluate` / `-fx`: channels and expressions](channels.md)).

For every operation, it is easier to think of pixel values as numbers with black as 0 and white as 1. In an HDRI build, intermediate values can go outside the range of 0 to 1, and they are clamped to the range when written to a file.
