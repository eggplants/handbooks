# Storage: where recordings live and how long they are kept

When you record calls, the disk fills up little by little. Once there is no free space, not only recordings but also the call history can no longer be written. On the "Storage" screen, you check what is using how much space and decide how long recordings are kept.

## Check usage

On the "Storage information" tab of "Storage" in the menu, the usage is shown by type. At first it says "No measurement yet", so press the refresh button at the top right to have it measure.

![The "Storage information" tab of "Storage". The usage by type is shown](../images/screen-storage-info.png)

Under Docker, the total capacity shown is the capacity of the host disk that holds `/storage`. If the host disk is shared with other uses, also look at the usage outside MikoPBX.

Recording files are placed under `/storage/usbdisk1/mikopbx/astspool/monitor/`, split into directories by year, month, day, and hour. To check the size with a command, do as follows.

```console
$ docker exec mikopbx du -sh /storage/usbdisk1/mikopbx/astspool/monitor
1020K	/storage/usbdisk1/mikopbx/astspool/monitor
```

This example is a state where only a few short calls have been recorded. The developers give about 14 MB per hour of calls as a guideline. An office with 10 hours of calls in total per day would accumulate about 50 GB in a year.

## Decide how long to keep recordings

On the "Local storage" tab, choose how long to keep recordings with "Recording retention period (total)". You can choose 1 month, 3 months, 6 months, 1 year, 3 years, or ∞ (unlimited). Recordings older than the period are deleted automatically. In a new MikoPBX it is set to 1 year.

How long to keep recordings cannot be decided by capacity alone. Some industries are required to keep call records for a set period, while on the other hand personal conversations should not be kept longer than necessary. Check your company's rules before you set it.

## Put recordings in the cloud

On the "Cloud storage S3" tab, you can set up automatic transfer of recordings to storage compatible with Amazon S3. Set the endpoint, the bucket, and the access key, and turn on "Automatic recording upload to cloud storage". It is an option when the volume of recordings is large and you cannot keep them long on the local disk.

## Add a disk

On a physical or virtual machine, you attach a disk for recordings from this screen. Under Docker, the equivalent is changing the volume or directory assigned to `/storage` to a place with more capacity. Stop the container, copy the contents of `/storage` to the new place, rewrite `volumes:` in `compose.yaml`, and start it again.
