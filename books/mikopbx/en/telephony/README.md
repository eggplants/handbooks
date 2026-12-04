# Telephony

Everything you can call in MikoPBX has a number, and that is not true only of people. A queue that lets several people answer incoming calls, a voice-prompt menu, and a conference room each have a number too, and dialing that number from an extension's phone connects you.

![Employees, queues, IVR menus, conferences, and applications each have a number](../images/numbers.svg)

Of the following five kinds of numbers, you create four from the "Telephony" menu. Dialplan applications are the exception: you create them from the [Modules](../modules/README.md) menu.

| Kind | Example number | What happens when you dial it |
|---|---|---|
| Employee | `204` | That person's phone rings |
| Call queue | `2010` | The phones of the employees in the queue ring, in the order you set |
| IVR menu | `2020` | A voice prompt plays, and the digit you press connects you to another number |
| Conference | `1111` | You enter a conference room and can talk with everyone who dialed the same number |
| Dialplan application | `10003246` | The logic you assigned runs |

The example numbers come from the sample data and from what this book creates. If you use a different number of digits for each kind, you can tell the kind from the number alone.

Because every kind can be reached by number, you can combine them freely. Sending "1" in an IVR menu to a queue, sending calls that nobody answers in a queue to an employee, or sending calls for an absent employee to another queue: each of these is just a matter of choosing a number in a destination field. Which number an incoming call from an outside line goes to is decided the same way ([Routing](../routing/README.md)).
