# More about the dialplan

A dialplan that only strings `Dial()` and `Playback()` together soon runs into its limits. You want calls to go to the sales staff during the day and to voicemail at night. You want to change the prompt depending on the caller's number. You want to reuse the same steps from several numbers.

The tools for this are computing values with expressions and functions, branching on conditions, subroutines, `Local` channels, and the built-in database (AstDB). Most of the examples in this chapter are checked without phones, by executing the dialplan from a `Local` channel with `channel originate`. The second half of the chapter explains what a `Local` channel is.

```console
$ asterisk -rx 'channel originate Local/820@internal application Wait 1'
```

With this line, Asterisk itself, in place of a phone, calls and executes the extension `820` in the `[internal]` context. The output of `NoOp()` records the execution in the `full` log. `820` is written on the next page.
