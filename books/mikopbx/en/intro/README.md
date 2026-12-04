# Overview

Two phones that only need to talk to each other do not need an exchange. You need one once there are more phones, outside lines join them, and you have to decide "who answers which call, and when". A PBX is an exchange that keeps those rules in one place and carries them out, and MikoPBX provides one as software.

![MikoPBX sits between the phones and the outside lines, and the administrator configures it from a browser](../images/architecture.svg)

Three parts with different roles run inside MikoPBX. Asterisk actually connects the calls. The web interface that the administrator opens is a web application that runs on Nginx and PHP. Between the two sits a configuration database, which holds whatever you save in the web interface. MikoPBX generates Asterisk's configuration files from the database and has Asterisk load them.

Administrators work only in the web interface and treat the configuration files as generated output. Knowing this relationship tells you where the settings are stored and what to back up.
