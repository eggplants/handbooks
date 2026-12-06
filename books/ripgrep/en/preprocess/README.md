# Preprocessing before the search

`rg` is a command that searches text files. Files in formats that cannot be read as they are, such as PDFs and compressed files, can be searched if they can be converted to text before the search.

`rg` has two mechanisms for inserting a conversion. `-z` passes compressed files through a decompression command such as `gzip` or `zstd` and searches the result. `--pre` lets you specify the command used for the conversion yourself. What the two share is that both run a command outside `rg` and search its output.

![A file is passed through a decompression or conversion command to become text, and then rg searches that text](../images/pre-pipeline.svg)
