# Addresses: choose the lines to process

`s/a/b/` runs on every line. If you want it to run only on line 10, or only on lines that contain `ERROR`, write an "address" before the command. A command without an address applies to all lines, and a command with an address applies only to the lines that the address designates.

![Placing an address before a command, whether a line number, a regular expression, or a range, selects only the target lines.](../images/address.svg)

The full form of a command is as follows.

```text
[address1[,address2]][!]command
```

You can omit the address, write one, or write two joined by a comma. Two addresses designate a "range". Adding `!` inverts the condition of the address. Whitespace between the address and the command is ignored.

Addresses take the following forms.

| Syntax | Selected lines |
|---|---|
| `N` | Line N |
| `$` | The last line |
| `/regexp/` | Lines that match the regular expression |
| `first~step` | Every *step* lines, starting at line *first* |
| `0,/regexp/` | From the start up to the first line that matches the regular expression |
