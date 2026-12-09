# Dialplan basics

Say alice dials `600`. What does Asterisk do with that number? The configuration that connects phones (`pjsip.conf`) decides who has arrived, but not how to respond to the call. That is decided by the dialplan, written in `extensions.conf`.

![When alice dials 600, Asterisk looks for 600 in the context internal and executes the applications in order from 1](../images/dialplan-structure.svg)

A dialplan is made of three nested levels. The outermost is the context (`[internal]`), and the `context=internal` written in the `endpoint` of a phone decides which context the processing starts from. Inside a context are numbers (extensions). If an extension with the same name as the dialed number is found, the steps inside it are executed one line at a time, in the order of numbers called priorities. Each line is a call to an application: `Answer()` answers, `Playback()` plays a sound, and `Hangup()` hangs up.

This chapter starts with how to write contexts, extensions, and priorities, then moves on to a dialplan that plays a sound, a prompt that branches on the key pressed, calling an extension, variables, number patterns, and combining contexts.
