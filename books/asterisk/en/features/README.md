# Hold, parking, paging, and conferences

The person who answers says "I'll put you through to the person in charge" and wants to hand the call to someone else. You want to take a call for someone who is away from their desk on a nearby phone. You want your voice to reach everyone at once. You want three or more people to talk together.

All of these are standard PBX features. Asterisk provides them through two mechanisms: features invoked with the keys of the phone (DTMF) during a call (the feature codes of `features.conf`), and applications called from the dialplan (`Park()`, `Page()`, `ConfBridge()`).

This chapter covers, in order, handing over a call with feature codes, parking, which sets a call aside, paging, which plays to several phones at once, and conference rooms. `MeetMe()` (the older conference room) is an old application that relies on the timing facility of DAHDI, and this build does not include it either. Use `ConfBridge()` for conference rooms ([Migrating from older versions](../appendix/migration.md)).
