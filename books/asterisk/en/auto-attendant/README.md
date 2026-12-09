# Auto attendant

A machine answers calls to the main number with "Press 1 for sales, 2 for support". An auto attendant (AA) sorts callers to their destinations by key press.

An auto attendant resembles IVR (interactive voice response), but its role is different. An auto attendant is a tool for putting callers through to people. Its menu is shallow, and in most cases a single key press reaches an extension or a department. IVR is a mechanism in which the machine looks up information in a system and answers (reading out a balance, for example), and it is covered in [Introduction to IVR](../ivr/README.md).

An auto attendant is built by combining parts from the earlier chapters: prompt sounds (`Background()`), key input (`WaitExten()`), destinations (`Dial()`, `Queue()`, `Directory()`, `VoiceMail()`), and branching on the time of day (`GotoIfTime()`).
