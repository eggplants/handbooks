# Module marketplace: add features

The standard voice prompts that callers hear, such as "Connecting you", are in English in a new MikoPBX. To switch them to Japanese, you install a module that holds Japanese audio. This page uses that language pack to show how to install a module.

## Install from the marketplace

Open "Module marketplace" in the menu and you see three tabs. "Installed modules" lists what you have installed, "Marketplace" lists what you can get, and "License management" is where you register for paid modules.

![The "Marketplace" tab of the modules screen. A coin icon to the left of a name marks a paid module, and a puzzle icon marks a free one](../images/screen-modules-market.png)

MikoPBX fetches the list in "Marketplace" from the developer's server on the Internet and displays it. You can narrow it by type with "Module category" at the top, and language packs are grouped in one category. Press the button at the right end of the module you want, and the download and installation start.

You can install free modules without registering. To use a paid module, you must register on the "License management" tab and obtain a license key.

## Enable it

Installed modules are listed on the "Installed modules" tab. Right after installation a module is disabled, so turn it on with the switch at the left end.

![The "Installed modules" tab. A module whose switch at the left end is on is enabled](../images/screen-modules-installed.png)

Once enabled, some modules add items to the menu on the left. With the Japanese language pack, "Language Pack - Japanese" is added to the Modules group of the menu.

## Check the effect of the language pack

When you enable the Japanese language pack, Japanese (listed as `日本語`) becomes available in "Language of system audio messages" under "General settings". When you choose it and save, Asterisk's default language switches.

```console
$ docker exec mikopbx grep defaultlanguage /etc/asterisk/asterisk.conf
defaultlanguage = ja-jp
```

From then on, number read-outs and standard announcements play in Japanese. Sound files you registered yourself are not affected by this setting.

## Main modules

The marketplace has more than 50 modules. About half are language packs, and the rest include the following. Names are given as displayed in the marketplace.

| Module | What it does | Price |
|---|---|---|
| Call group management | Divides employees into groups and sets, for each group, the outgoing routes it can use and the range of call pickup | Free |
| Backup&Recovery module | Takes backups of the settings and data, and restores them | Free |
| Call Routing Map | Shows the paths of incoming and outgoing calls as a diagram | Free |
| Phonebook | A phone book | Free |
| Generator Let's Encrypt SSL certificate | Obtains the HTTPS certificate for the web interface from Let's Encrypt | Free |
| Integration module for Telegram messenger | Notifies Telegram of missed calls | Free |
| Access Control Management | Adds users of the web interface and separates their permissions | Paid |
| Extended call history in MikoPBX | Extends the display of the call history | Paid |

**A module is a program that runs inside MikoPBX and can alter settings and calls.** Besides modules from the developers, the marketplace list also includes modules made by third parties. Before you install one, check the "Creator" column and the link to its description.

## Install from a file

"Upload new module" on the "Installed modules" tab is the button that sends a module file (zip) from your computer to MikoPBX and installs it. Use it for a MikoPBX that is not connected to the Internet, or for a module you made yourself.

## Remove

To remove a module you no longer use, turn it off with the switch and then remove it with the trash button at the right end.
