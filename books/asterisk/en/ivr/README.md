# Introduction to IVR

Some phone lines work like the automated service of a bank: the caller enters an account number with the keys, and a machine reads out the balance. This is IVR (Interactive Voice Response). It takes key input (or speech), looks up information in a system, and the machine answers by voice.

IVR has a different role from an auto attendant ([Auto attendant](../auto-attendant/README.md)). An auto attendant puts callers through to a person or a department. IVR settles the caller's business by machine, without connecting them to a person.

Asterisk has several tools for building IVR.

| Method | What it suits |
|---|---|
| The dialplan and `func_odbc` | Simple prompts that only look up a database |
| `CURL()` | Simple integration that calls a web API (HTTP) |
| AGI | An external program controls calls one at a time ([AGI](../agi/README.md)) |
| AMI | An external program monitors and operates the PBX ([Call files and AMI](../ami/README.md)) |
| ARI | An external application controls the whole of a call ([ARI](../ari/README.md)) |

An IVR with complex branching or several external systems quickly becomes hard to follow when written in the dialplan. The common approach is to leave it to an ordinary programming language (Python, Node.js, and so on) through AGI or ARI. This chapter runs the simplest combination (key input and an HTTP API).

Speech recognition (answering by voice instead of keys) and speech synthesis (making audio from text) use external services. Asterisk can work with them through `res_speech` and a mechanism called AEAP (Asterisk External Application Protocol). The environment of this book has no speech services, so this was not verified by running it.
