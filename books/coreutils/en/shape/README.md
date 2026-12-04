# Extracting and reshaping

You want only the 7th column of a log. You want to swap the columns of a CSV file. You want to convert uppercase to lowercase. You want to wrap long lines. You want to split a huge file into pieces of 1000 lines. Commands that process text fall into those that work in units of lines and those that work in units of characters.

`cut` and `paste` handle columns (fields), `tr` handles characters, `fold` and `fmt` handle line length, and `split` and `csplit` handle how a file is divided.
