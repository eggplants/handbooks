# ARI

AGI hands the control of one call to an outside program partway through the dialplan. Sometimes, though, an outside application wants to decide the whole of a call: who is connected to whom, how audio is played, how a conference is put together. Call center screens, web services that use calls, and custom conferencing systems are examples. The dialplan cannot express all of it.

ARI (the Asterisk REST Interface) is the interface for that. It exposes the features of Asterisk as an HTTP REST API and passes the events of calls to the outside application over a WebSocket. The application can be written in any programming language. It only has to be able to use HTTP and WebSocket.

A call in ARI is handed to an application called Stasis. When `Stasis(app-name)` in the dialplan is executed, the channel moves into the world of ARI, and the dialplan stops until the application finishes. The application receives the `StasisStart` event over the WebSocket and, through the REST API, answers the channel, plays audio, connects it to a bridge, and hangs it up.

| Role | Interface | Example |
|---|---|---|
| Send commands | REST API (HTTP) | `POST /ari/channels/{id}/answer` |
| Receive events | WebSocket | `StasisStart`, `PlaybackFinished`, `StasisEnd` |
| Hand over a call | `Stasis()` in the dialplan | `exten => 970,1,Stasis(hello)` |

This chapter enables ARI and calls the REST API, and then runs a small Stasis application in Python that answers a call and plays a sound.
