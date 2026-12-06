# Character encodings and binary files

The contents of a file are just a sequence of bytes. When `rg` opens a file, it puts that byte sequence into a form it can search. First, if there is a UTF-16 BOM, it converts the contents to UTF-8; if you specified an encoding with `-E`, it converts from that encoding to UTF-8. Then it checks whether the contents have a NUL byte, to decide whether the file is binary.

![The flow after a file is opened: convert the encoding to UTF-8, decide whether the file is binary by looking for NUL bytes, and then search](../images/decode-flow.svg)

The pattern is read as a UTF-8 string. A Japanese pattern therefore does not match a file written in an encoding other than UTF-8 unless you specify `-E`, and there is no error: the result is simply that no line matched. When you search a Japanese file and nothing comes out, suspect the encoding first.
