# User-defined functions and `@include`

You find yourself writing the same code over and over. You want to put the parts that recur in a program, such as a threshold test or date formatting, into functions.

## Defining a function

Define a function with `function name(parameters, …) { … }`. Use `return` to return a value. You can abbreviate it to `func`.

```console
$ gawk 'function max(a, b) { return a > b ? a : b } BEGIN { print max(3, 7) }'
7
```

You can write a function anywhere in the program, and you can call it from lines before its definition. Recursion also works.

```console
$ gawk 'function fact(n) { return n <= 1 ? 1 : n * fact(n - 1) } BEGIN { print fact(10), fact(20) }'
3628800 2432902008176640000
```

## Arguments and local variables

A scalar argument (a number or a string) is passed as a copy of its value. Changing it inside the function does not affect the caller. An array is passed by reference, so changes to its elements made inside the function remain in the caller.

```console
$ gawk 'function fill(arr) { arr["k"] = "v" } function bump(n) { n++ } BEGIN { fill(a); bump(x); print a["k"], x + 0 }'
v 0
```

awk has no syntax for declaring local variables. Instead, **use the parameters that the call does not pass as local variables**. By convention, you put extra spaces after the real parameters to set the local variables apart.

```console
$ gawk 'function add(a, b,   tmp) { tmp = a + b; return tmp } BEGIN { print add(1, 2), "[" tmp "]" }'
3 []
```

`tmp` is a variable that exists only inside `add` and is not visible from `BEGIN`. If you forget to declare a local variable this way, it becomes a global variable and overwrites a variable of the same name in the caller.

## Indirect calls: `@name()`

Put the name of a function in a string variable, and you can call it with `@variable-name(arguments)`. This lets you switch the function being called at run time.

```console
$ gawk 'function sq(x) { return x * x } function twice(f, v) { return @f(@f(v)) } BEGIN { print twice("sq", 3) }'
81
```

## `@include`: split code into files

Gather functions in a file and pull it in with `@include "filename"`. Write `@include` outside rules and functions; inside `BEGIN` it causes a syntax error. gawk searches for the file in the directories in `AWKPATH`.

```console
$ cat > mylib.awk <<'EOF'
function max(a, b) { return a > b ? a : b }
EOF
$ cat > main.awk <<'EOF'
@include "mylib.awk"
BEGIN { print max(3, 7) }
EOF
$ gawk -f main.awk
7
```

gawk ships with libraries of commonly used functions, such as `getopt`, `join`, `ctime`, `readfile`, and `assert`. You can include them without the extension, as in `@include "getopt"`.
