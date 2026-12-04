# Tidy up whitespace and blank lines

`dirty.txt` has trailing whitespace and consecutive blank lines. With `cat -A`, tabs show as `^I` and the end of each line as `$`.

```console
$ cat -A dirty.txt
name = alice   $
$
$
$
city = tokyo^I$
$
  done  $
```

## Remove trailing whitespace

```console
$ sed 's/[[:space:]]*$//' dirty.txt | cat -A
name = alice$
$
$
$
city = tokyo$
$
  done$
```

`[[:space:]]*$` matches the run of spaces and tabs at the end of a line.

## Remove both leading and trailing whitespace

```console
$ sed 's/^[[:space:]]*//;s/[[:space:]]*$//' dirty.txt | cat -A
name = alice$
$
$
$
city = tokyo$
$
done$
```

## Delete blank lines

```console
$ sed '/^$/d' dirty.txt
name = alice   
city = tokyo	
  done  
```

To delete lines that contain only whitespace too, use `/^[[:space:]]*$/d`.

## Squeeze consecutive blank lines into one

```console
$ sed '/./,/^$/!d' dirty.txt | cat -A
name = alice   $
$
city = tokyo^I$
$
  done  $
```

`/./,/^$/` is the range from a non-empty line to the next blank line. `!d` deletes everything outside that range. In other words, the second and later blank lines of a run are deleted. Blank lines at the start of the file are also outside the range, so they are deleted too.

## Add line numbers

Print the line number on its own line with `=`, join it to the following line with `N`, and the output comes close to that of `cat -n`.

```console
$ sed = fruits.txt | sed 'N;s/\n/\t/' | head -3
1	apple
2	banana
3	cherry
```

## Convert CRLF to LF

```console
$ printf 'a\r\nb\r\n' | sed 's/\r$//' | od -c | head -1
0000000   a  \n   b  \n
```
