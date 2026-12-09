# AGI

Some processing is hard to write in the dialplan: for example, looking up an in-house database by the caller's number under complicated conditions and deciding what to read out. For that, the dialplan calls an outside program (such as a Python script) partway through and hands it the control of the call. This mechanism is AGI (the Asterisk Gateway Interface).

AGI is the interface in the direction in which Asterisk calls an outside program. The program exchanges commands and results with Asterisk through standard input and standard output (or a network connection).

AGI comes in three forms.

| Form | How it works |
|---|---|
| Process | For each call, Asterisk starts the script as a child process. They communicate over standard input and output |
| FastAGI | The script runs as a server that listens on TCP, and Asterisk connects to it. This saves the startup cost, and the script can run on another machine |
| Async AGI | Controls the call asynchronously through an AMI connection |

This chapter runs the process form and FastAGI.
