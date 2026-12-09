# Speed and resources

When you handle large images, ImageMagick uses a lot of memory and processing takes time. If you know what the resources are being used for, you can set limits and speed up processing.

- Decide how much memory and disk it may use ([`-limit`: set limits on memory and disk](limits.md)).
- Measure and compare ways of speeding up processing, such as avoiding reading the pixels, shrinking at read time, and running in parallel ([Process large images quickly](large-images.md)).

Measured times change from machine to machine. The numbers in this chapter were measured in the execution environment of this book, and you should read them as a guide to the ranking and the ratios.
