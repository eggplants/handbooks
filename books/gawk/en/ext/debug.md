# `--lint` / `--profile` / `--debug`: inspect a program

The result is wrong, and you cannot tell where it goes wrong. gawk has `--lint`, which checks how the program is written, `--profile`, which counts how many times each line runs, and `--debug`, which follows the program one line at a time.

## `--lint`: warn about suspicious code

With `--lint` (`-L`), gawk warns about code that tends to cause mistakes, such as references to uninitialized variables, assignments inside conditions, and unused functions.

```console
$ gawk --lint 'BEGIN { x = 1; print y }'
gawk: cmd. line:1: warning: reference to uninitialized variable `y'
$ gawk --lint 'BEGIN { if (x = 1) print "assign in cond" }'
gawk: cmd. line:1: warning: assignment used in conditional context
assign in cond
$ gawk --lint 'function unused() { } BEGIN { print "run" }'
gawk: warning: function `unused' defined but never called directly
run
```

Warnings go to standard error, and the program keeps running. With `--lint=fatal`, you can turn warnings into fatal errors.

## `--profile`: count executions

With `--profile=file`, gawk writes a formatted copy of the program with the number of times each line was executed.

```console
$ gawk --profile=prof.out '$3 > 0 { n++ } END { print n }' staff.txt
3
$ tail -n +3 prof.out
	# Rule(s)

     5  $3 > 0 { # 3
     3  	n++
	}
	# END rule(s)

	END {
     1  	print n
	}
```

The count appears to the left of each rule that ran. In this example, the number of lines that match `$3 > 0` is 3. To use only the formatting of the program, use `--pretty-print` (`-o`). The program is not run.

```console
$ gawk -o- 'BEGIN{for(i=0;i<3;i++)s+=i;print s}'
BEGIN {
	for (i = 0; i < 3; i++) {
		s += i
	}
	print s
}
```

## `--debug`: the interactive debugger

With `--debug` (`-D`), the program runs under a debugger similar to gdb. Set a stopping point with `break`, start with `run`, inspect variables with `print`, and advance one line at a time with `step`.

```console
$ cat > sum.awk <<'EOF'
{ total += $3 }
END { print total }
EOF
$ printf 'break sum.awk:2\nrun\nprint total\nstep\nquit\n' | gawk --debug -f sum.awk staff.txt
Breakpoint 1 set at file `sum.awk', line 2
Starting program:
Stopping in END ...
Breakpoint 1, main() at `sum.awk':2
2       END { print total }
total = 44
44
Program exited normally with exit value: 0
```

**`--debug` works only when you pass the program from a file with `-f`.** You cannot debug a program written directly on the command line.

```console
$ gawk --debug 'BEGIN { print 1 }'
Can only debug programs provided with the `-f' option.
```

In a terminal, you type the commands one line at a time. `help` shows a list of commands. With a gawk built with GNU Readline, you can also use history and line editing.
