# Compositing

The ways to combine several images into one fall into two kinds: overlaying them or lining them up.

- Overlay images to make a logo watermark or a semi-transparent effect ([`-composite` / `-compose`: overlay images](composite.md)).
- Line up images vertically or horizontally ([`-append` / `+append`: line up images](append.md)).
- Turn many images into a labeled list ([`magick montage`: make a contact sheet](montage.md)).

The order in which you overlay images and the order in which you line them up are both the order written on the command line. The idea of the image list is explained in [The image list and parentheses](../cli/image-list.md).
