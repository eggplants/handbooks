# Logs and call records

A call was cut off, audio is heard on only one side, calls to outside lines have stopped working. The only clues to the cause are in the records that the PBX left. Asterisk keeps its records in three layers.

| Layer | What is kept | Configuration |
|---|---|---|
| Logs | Records of what the PBX did: startup, warnings, errors, the progress of call handling, authentication failures | `logger.conf` |
| CDR (Call Detail Record) | A summary of each call: from whom to whom, when, for how many seconds, and with what result | `cdr.conf` and the modules for each destination |
| CEL (Channel Event Logging) | Each of the events in the course of a call: a channel was created, answered, entered a bridge, hung up | `cel.conf` and the modules for each destination |

For "I want to total last month's call time by number", use CDR. For "Why was this call transferred three times?", use CEL and the logs. For "There are strange registration attempts", use the security level of the logs. Queue statistics are kept in `queue_log` ([`queue_log`: queue statistics](../queues/queue-log.md)).

Besides files, CDR and CEL can also be written to a database ([Writing call records and the queue log to a database](../database/cdr.md)) and to AMI.
