# Checking registration

The screen of the phone says "registered", but the extension does not ring. Before you trust what the phone displays, check on the Asterisk side whether the location of the phone is really recorded.

## `pjsip show contacts`: see the registered locations

Look at the state after the phones of alice and bob have registered.

```console
$ asterisk -rx 'pjsip show contacts'

  Contact:  <Aor/ContactUri..............................> <Hash....> <Status> <RTT(ms)..>
==========================================================================================

  Contact:  alice/sip:alice-0x5f685e506d50@192.168.50.31:5 b3d9a7c0db NonQual        -nan
  Contact:  bob/sip:bob-0x634b997cb600@192.168.50.32:5060  e12c114c59 NonQual        -nan

Objects found: 2
```

From the left, the columns are `AOR name/Contact URI`, a hash that identifies the Contact, the status, and the round-trip time (RTT). The URI column has a fixed width, and a long URI is cut off at the right. The `alice-0x…` part of the URI is a value that the phone (baresip here) announced, and it differs from one phone model to another.

The status `NonQual` means that Asterisk is not checking whether this location is alive. To have it checked, add `qualify_frequency` to the `aor`. Asterisk then sends a SIP `OPTIONS` to the phone every given number of seconds and considers the location alive if a reply comes back.

```console
$ sed -i '/^type=aor/a qualify_frequency=30' /etc/asterisk/pjsip.conf
$ asterisk -rx 'module reload res_pjsip.so'
Module 'res_pjsip.so' reloaded successfully.
$ asterisk -rx 'pjsip show contacts'

  Contact:  <Aor/ContactUri..............................> <Hash....> <Status> <RTT(ms)..>
==========================================================================================

  Contact:  alice/sip:alice-0x5f685e506d50@192.168.50.31:5 b3d9a7c0db NonQual        -nan
  Contact:  bob/sip:bob-0x634b997cb600@192.168.50.32:5060  e12c114c59 NonQual        -nan

Objects found: 2
```

**Even after the configuration is applied, the status of a Contact that is already registered stays `NonQual`.** `qualify_frequency` is copied to a Contact at the moment the Contact registers. The status becomes `Avail` the next time the phone registers. Here the phones are made to register again.

```console
$ asterisk -rx 'pjsip show contacts'

  Contact:  <Aor/ContactUri..............................> <Hash....> <Status> <RTT(ms)..>
==========================================================================================

  Contact:  alice/sip:alice-0x5f685e5f6030@192.168.50.31:5 8862c5e402 Avail         0.850
  Contact:  bob/sip:bob-0x634b997c7030@192.168.50.32:5060  0b0a4ebda9 Avail         0.588

Objects found: 2
```

`Avail` means that a reply arrived. When a phone loses power or its network and stops replying, its Contact becomes `Unavail`, and the state of the extension in `pjsip show endpoints` changes to `Unavailable`. The number at the right is the time that the `OPTIONS` round trip took, in milliseconds.

## `pjsip show endpoints`: see the state of the extensions

```console
$ asterisk -rx 'pjsip show endpoints' | sed -n 12,30p

 Endpoint:  alice                                                Not in use    0 of inf
     InAuth:  alice/alice
        Aor:  alice                                              1
      Contact:  alice/sip:alice-0x5f685e5f6030@192.168.50. 8862c5e402 Avail         0.850

 Endpoint:  bob                                                  Not in use    0 of inf
     InAuth:  bob/bob
        Aor:  bob                                                1
      Contact:  bob/sip:bob-0x634b997c7030@192.168.50.32:5 0b0a4ebda9 Avail         0.588


Objects found: 2
```

The state of an extension is `Unavailable` (no location), `Not in use` (a location exists and no channel is in a call), or `In use` (in a call). `0 of inf` is the number of channels in a call and the maximum allowed.

## When registration fails

### The password is wrong

When a phone with the wrong password tries to register, a NOTICE appears in the `full` log.

```console
$ tail -n 1 /var/log/asterisk/full
[Dec  7 12:42:28] NOTICE[46805] res_pjsip/pjsip_distributor.c: Request 'REGISTER' from '<sip:alice@192.168.50.10>' failed for '192.168.50.33:5060' (callid: c67e7c992d83e9b2) - Failed to authenticate
```

The same line repeats many times because the phone keeps retrying the registration. An attack from outside that guesses passwords by brute force leaves the same kind of lines in the log. The chapter [Security](../security/README.md) covers a countermeasure that uses this line.

### A second phone registers to the same extension

When another phone (another Contact) tries to register with the correct password to an `aor` with `max_contacts=1`, it is refused.

```console
$ tail -n 1 /var/log/asterisk/full
[Dec  7 12:42:32] WARNING[46805] res_pjsip_registrar.c: Registration attempt from endpoint 'alice' (192.168.50.33:5060) to AOR 'alice' will exceed max contacts of 1
$ asterisk -rx 'pjsip show contacts'

  Contact:  <Aor/ContactUri..............................> <Hash....> <Status> <RTT(ms)..>
==========================================================================================

  Contact:  alice/sip:alice-0x5f685e5f6030@192.168.50.31:5 8862c5e402 Avail         0.850
  Contact:  bob/sip:bob-0x634b997c7030@192.168.50.32:5060  0b0a4ebda9 Avail         0.588

Objects found: 2
```

The phone receives `403 Forbidden`. The existing location of alice stays in place. If a phone is power-cycled and registers again to the same extension with a different Contact, the new registration is refused for as long as the old location remains. Writing `remove_existing=yes` in the `aor` makes it accept the new registration and push out the old location. If you want a mobile phone and a desk phone to ring at the same time for one extension, set `max_contacts` to 2 or more.
