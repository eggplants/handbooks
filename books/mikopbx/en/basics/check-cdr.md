# Check the result in the call history

When someone says a call did not go through, the first place to look is the call history. For every call, MikoPBX records the caller, the callee, the start time, and the length of the call. Calls that nobody answered are recorded too.

Open "Call history" in the menu, and today's calls are listed, newest first.

![The call history. Open the row of an answered call to play its recording; calls that went unanswered are shown in red](../images/screen-cdr-list.jpg)

This example has two calls from Alice (204) to Bob (205). The red row at the bottom is a call that Alice hung up before Bob answered, and its "Duration" is empty. The top row is a call that Bob answered, and they talked for 39 seconds.

For an answered call, open the row with the arrow at its left end to play the recording. To the right of the play button, the recording format (WEBM) and length are shown, and the button next to them downloads the recording file.

## Narrow down with the fields at the top

Use the field at the top left to specify a period, and the field to its right to specify a number or a name. Even on a day with many calls, entering an extension number leaves only the calls that involve that extension.

## About recording

By default, both calls on outside lines and calls between extensions are recorded. You can change whether calls are recorded for the whole PBX on the "Call Recording" tab of "General settings", and per employee in "Advanced settings" of the form ([General settings: set PBX-wide defaults](../system/general-settings.md)). Recording files are kept in `/storage` and only accumulate, so decide how long to keep them ([Storage: where recordings live and how long they are kept](../maintenance/storage.md)).

Before you record calls, check the rules of the country or region where you use the system to find out whether you must tell the other party. MikoPBX has a setting that plays a voice message at the start of a call to announce that it is being recorded.

Narrowing down the call history and retrieving it through the API are explained in [Call history: look up records and recordings](../telephony/cdr.md).
