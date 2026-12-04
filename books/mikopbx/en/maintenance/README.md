# Maintenance

Once configured, a PBX becomes something that is simply expected to be running. The job of operating it is to keep it that way: move to new versions, look for the cause when something goes wrong, keep the disk from overflowing, and be ready to restore it when it breaks.

With MikoPBX running under Docker, most of these tasks come down to operating on containers and volumes. There is one guiding idea, as seen in [Installing MikoPBX](../intro/install.md): all state lives in the two volumes `/cf` and `/storage`, and the container is disposable.

| Task | What you do |
|---|---|
| Update | Delete the container and recreate it from the new image. Keep using the same volumes |
| Backup | Copy the contents of the two volumes to another place |
| Restore, migration | Put the saved contents back into the volumes and start the container |
| Investigation | Read the logs under `/storage`. You can also read them in the web interface |

Of the four screens in the "Maintenance" menu of the web interface, "PBX update" and "Restart" are replaced by container operations under Docker. "System logs" and "Storage" can be used as they are under Docker.
