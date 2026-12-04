# Log in to the web interface

Open `http://127.0.0.1:8080` in a browser and the login screen appears. The initial login name and password are both `admin`.

## Change the display language

The web interface is displayed in English at first. Choose a language from the language selector above the login form, and the display switches to it. After you have logged in, you can choose in the same way from the flag in the bar at the top of the screen. The selected language is saved in the settings, so the next time you open the web interface it appears in that language.

![The login screen. The selector at the top changes the display language](../images/screen-login.png)

## Change the initial password

If you log in with `admin` as the password, you are taken to the "WEB interface password" tab of "General settings", where a warning asks you to set a new password.

![Logging in with the default password leads to a screen that asks you to change it](../images/screen-password-default.jpg)

Enter the new password in "Password" and "Re-enter password", and press "Save". MikoPBX rates the strength of the password you enter and rejects simple ones, such as those that appear in a dictionary. For example, if you enter `password123`, the warning "This password is too common and easily guessable." appears below the field. Make the password at least 8 characters long, and include uppercase letters, lowercase letters, and digits.

**While the default password is in use, any attempt to open another screen sends you back to this tab.** Anyone who can log in to the web interface can do everything from viewing the passwords of extensions to wiping all settings, so MikoPBX does not let you continue configuring with the default password.

You can change the login name as well, in "Login" on the same tab.

## Layout of the screen

The menu on the left is divided into six groups, by what you configure.

| Group | What you configure |
|---|---|
| Telephony | Extensions, call queues, IVR menu, conferences, sound files, call history |
| Routing | Providers for outside lines, routing of incoming and outgoing calls, handling of time outside business hours |
| Modules | The marketplace for additional features, dialplan applications |
| Maintenance | Updates, logs, storage, restart |
| Network and Firewall | The network, access restrictions, blocking of brute-force attempts |
| System | PBX-wide settings, date and time, mail, connections from external programs |

Part 2 of this book follows the order of this menu. If you type an extension number or a name into the search field at the top of the screen, you can jump straight to the settings of an employee or a queue.

## Data that is there from the start

A new MikoPBX comes with sample data that shows how things work: three employees (extensions 201 to 203), two call queues (2001 and 2002), an IVR menu (2003), a conference (1111), a disabled provider named "Demo provider", and the incoming and outgoing routes that use it.

The sample data can be read as configuration examples. This book leaves it in place and adds its own employees. Before you start operating the PBX, delete what you do not use.
