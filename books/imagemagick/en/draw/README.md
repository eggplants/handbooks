# Drawing and text

ImageMagick does more than process photos. It can also draw figures and text on an image that starts out empty. This chapter looks at the tools for drawing, in four parts.

- Draw shapes by giving coordinates ([`-draw`: draw shapes](shapes.md)).
- To draw text, you have to choose a font ([`-font` / `-pointsize`: choose a font](fonts.md)).
- Once the font is chosen, you can put text on an image, or make an image of only text ([`-annotate` / `label:` / `caption:`: draw text](text.md)).
- An image of only a color or a pattern is generated instead of drawn ([`gradient:` / `xc:` / `pattern:`: generate images](generate.md)).

This is useful when you mass-produce standard images, such as OGP images and decorated screenshots, with a script.
