# Basic usage

A MikoPBX that has just started has none of your phones connected yet. The first goal is to create two extensions, place a call from one to the other, and check its record in the web interface. Once you can do that, you will have seen how a setting turns into a call.

![Two phones register with MikoPBX, the call connects through MikoPBX, and a record is kept](../images/first-call.svg)

A call between extensions proceeds in this order.

1. When you create an employee in the web interface, an extension number and a SIP password are assigned.
2. The phone registers with MikoPBX using that number and password. MikoPBX remembers the phone's current address for each number.
3. When one phone dials the other's extension number, MikoPBX rings the other phone.
4. When the call ends, the call history records who called whom and when. Calls are recorded by default.

In MikoPBX terms, a person who has an extension is an "employee". An extension number belongs to a person, not to a phone, and the name, email address, and forwarding destination for when the person is away are also set per employee.
