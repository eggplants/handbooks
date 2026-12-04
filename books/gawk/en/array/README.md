# Arrays

Counting the entries for each IP address in a log, dividing a roster by department, printing each duplicated line only once: these are jobs of the "count per same value" kind, and gawk can write them with a single array. An array in awk is an associative array, in which any string can be a subscript.

![A string is used as the subscript (key) to retrieve a value. Each key has its own value, as in `a["x"]`](../images/array.svg)

An associative array is a table of key and value pairs. A value used as a subscript becomes a key after being converted to a string, even if it is a number.
