# Date and time: time zone and clock synchronization

The times in the call history are off by 6 hours. The after-hours announcement plays even though it should be business hours. Symptoms like these appear when MikoPBX's clock is not set to Japan time. The time zone of a new MikoPBX is Europe/Moscow, so if you use it in Japan, fix it first.

The "Date and time" menu has three items.

| Item | Contents |
|---|---|
| Timezone | The region used to display times and to decide off-work times |
| Adjust time manually | When on, you set the time by hand |
| NTP servers | The servers to synchronize the time with. The default is `0.pool.ntp.org` |

Choose "Asia/Tokyo" in "Timezone" and save. When you save, the time displayed inside the container switches immediately.

```console
$ docker exec mikopbx date
Thu Dec  3 21:09:45 JST 2026
```

The times of call history records made before you changed the time zone do not change. If you fix it before you start operating, no records with shifted times are left.

## Specify it with an environment variable

If you pass `PBX_TIMEZONE=Asia/Tokyo` when you create the container, you do not need to fix it on the screen. However, it takes effect from the second start ([Installing MikoPBX](../intro/install.md)). Right after the first start, `Asia/Tokyo` is saved in the settings, but the time is still displayed in the previous time zone.

## Time synchronization under Docker

The container's clock is the host's clock itself. You cannot move the time forward or back from inside the container, so when the time is wrong, fix it on the host. In MikoPBX's startup log too, the time synchronization setting is shown as `SKIP`.
