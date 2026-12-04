# Output

If you only want to send the result to standard output, `print` is enough. But when you want to split the results into a file for successes and a file for failures, pass them to `sort` to be ordered, or give input to another command and receive its output, you need to choose where the output goes.

![The output of `print` goes to standard output, a file, a pipe to a command, or a two-way pipe](../images/output.svg)
