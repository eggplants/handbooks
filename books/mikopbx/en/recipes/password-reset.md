# If you forget the web interface password

You have taken over a MikoPBX that your predecessor set up, but you do not know the web interface password. The login screen has no link for resetting the password. You return the password to its initial state from MikoPBX's console menu. What you need is the right to log in to the host that runs the container.

## Open the console menu

Start the console menu inside the container.

```console
$ docker exec -it mikopbx /etc/rc/console_menu
```

The following screen appears.

```text
    *** MikoPBX v.2026.9.5 in DOCKER (x64)
        MikoPBX system
    --  PBX console setup  -------------------------------------------------
    >
      [1] Change language
      [2] Network and Connection
      [3] Monitoring and Diagnostics
      [4] System
      [5] Back to status screen
      [6] Console
```

## Reset the password

Press `4` to enter "System", and the following menu appears.

```text
    System
    ========================================================================
    > [1] Reset admin password
      [2] Reboot system
      [3] Check system integrity
      [4] Manage modules
      [5] Go back
```

Press `1` and you are asked to confirm, so answer `y`.

```text
  Do you want reset password? (y/n):
Password successfully reset. New login: admin. New password: admin.
```

The login name and the password both return to `admin`. If you exit the menu and log in to the web interface as `admin`, you are taken to the screen for setting a new password ([Log in to the web interface](../basics/login.md)).

**Right after the reset, MikoPBX can be entered by anyone with the default password.** After you reset it, log in without delay and set a new password. If the web interface is reachable from the Internet, temporarily close connections to the web interface with the host's firewall before you reset it.

## What this method means

Anyone who can run `docker exec` on the host can do whatever they want with MikoPBX without knowing the web interface password. To protect MikoPBX, you have to limit who can log in to the host, not only protect the web interface password.

Besides the password, the console menu lets you change the display language, diagnose the network, restart, and so on. It is worth remembering as an entry point for when the web interface stops opening.
