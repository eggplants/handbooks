# Exit status

| Exit status | Meaning |
|---|---|
| 0 | One or more matching lines were found. With `-q`, it is 0 if a match is found, even if there was an error |
| 1 | No matching line was found (and there was no error) |
| 2 | An error occurred. Even if a match was found, an error makes it 2 |

How to use the exit status was explained in [Exit status](../basics/exit-status.md).
