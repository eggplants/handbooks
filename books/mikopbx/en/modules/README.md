# Modules

What you can configure in the forms on the screen has limits. "I want to divide employees into groups and restrict outgoing calls for each group." "I want missed calls reported to a chat." "I want callers to enter a member number in the middle of the announcement." MikoPBX answers requests like these in two ways.

One is the module, which adds a whole set of features at once. A module adds menus to the MikoPBX web interface, takes part in generating the configuration, and runs its own processing when needed. You choose modules made by the developers or by third parties in the marketplace and install them.

The other is the dialplan application. Here you create one number and write yourself what happens when a call arrives at it. It suits needs that a few lines of Asterisk dialplan or PHP can cover.

| | Module | Dialplan application |
|---|---|---|
| Where you get it | Install it from the marketplace | Write it yourself |
| What it can do | Add screens, settings, and processing | The processing of one number |
| Suited to | Adding ready-made features | Small custom processing |

MikoPBX's terminology is confusing in one place. In the menu of the web interface, the module list is "Module marketplace", and it contains a tab named "Marketplace". This book calls the whole screen of that menu entry the "modules screen" and the tab "Marketplace".
