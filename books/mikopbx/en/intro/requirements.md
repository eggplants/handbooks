# System requirements

To run MikoPBX under Docker, all you need is a Linux host that can run Docker. Images are available for both x86-64 (`linux/amd64`) and ARM64 (`linux/arm64`), so MikoPBX also runs on ARM boards such as the Raspberry Pi.

## Host specifications

The MikoPBX README gives the following configurations as a guide, by the number of simultaneous calls.

| Simultaneous calls | CPU | Memory | Disk |
|---|---|---|---|
| 5 to 10 | 1 GHz x86-64 or ARM64, 1 to 2 cores | 2 GB | 1 GB for the system, 50 GB for recordings |
| Up to 25 | 3 GHz x86-64 or ARM64 | 2 GB | Same |
| More than 25 | Two 3 GHz x86-64 CPUs | 4 GB or more | Same |

On the machine used for this book, a freshly started container used about 420 MiB of memory with no calls in progress. Call recordings take up most of the disk. Once you decide how long to keep recordings, you can estimate the capacity you need ([Storage: where recordings live and how long they are kept](../maintenance/storage.md)).

## Network

Phones register with MikoPBX over SIP, and audio flows over RTP. By default MikoPBX uses port 5060 for SIP and UDP ports 10000 to 10800 for RTP, so these ports must be open between the phones and MikoPBX. The full list of ports is in [Ports used](../appendix/ports.md).

With Docker, the standard setup attaches the container directly to the host's network (`network_mode: host`). A PBX uses wide port ranges, as RTP does, and limits access by the source IP address. Neither fits a bridge network, which publishes ports one at a time. The chapter [Network and Firewall](../network/README.md) explains why.

## Phones

Any device that supports SIP can serve as an extension, whatever the model. Besides IP phones for the desk, softphones that run on a PC or a smartphone also work. The examples in this book register two command-line SIP clients to check that calls work.

## Browser for the web interface

Open the web interface in a current browser with JavaScript enabled. You can choose the display language from 26 languages, including Japanese.
