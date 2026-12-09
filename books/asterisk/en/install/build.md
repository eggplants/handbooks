# Building from source

The Asterisk you get from packages is old, or not distributed at all ([Distribution packages](packages.md)). To use series 24, the LTS, build from source. The steps are, in order: get the source, prepare the prerequisite packages, run `./configure`, select modules, run `make`, and run `make install`. Installing the sample configuration files finishes the job.

The examples below were run as root in a clean Debian 13 (trixie) container, in an environment with 8 cores.

## Getting the source

```console
$ wget -q https://downloads.asterisk.org/pub/telephony/asterisk/asterisk-24.0.0.tar.gz
$ wget -q https://downloads.asterisk.org/pub/telephony/asterisk/asterisk-24.0.0.sha256
$ ls -l asterisk-24.0.0.tar.gz
-rw-r--r-- 1 root root 26477455 Nov  5 13:20 asterisk-24.0.0.tar.gz
$ sha256sum -c asterisk-24.0.0.sha256
asterisk-24.0.0.tar.gz: OK
$ tar xzf asterisk-24.0.0.tar.gz
$ cd asterisk-24.0.0
$ ls -d */ | tr '\n' ' '
ChangeLogs/ addons/ agi/ apps/ autoconf/ bridges/ build_tools/ cdr/ cel/ channels/ codecs/ configs/ contrib/ doc/ formats/ funcs/ images/ include/ main/ menuselect/ pbx/ phoneprov/ res/ rest-api-templates/ rest-api/ sounds/ static-http/ tests/ third-party/ utils/
```

The tarball is 26,477,455 bytes (about 25 MiB). A SHA-256 file sits in the same place, so check the download against it to detect corruption or substitution. A supported series is also available under the name `asterisk-24-current.tar.gz`, which points to the latest release of that series ([Release series and choosing a version](../architecture/versions.md)). This example uses `asterisk-24.0.0.tar.gz` to pin the version.

The extracted tree contains `channels` (channel drivers), `apps` (applications), `res` (resources), `configs` (sample configuration), `contrib` (helper scripts), and more. Each kind of module has its own directory ([Modules: the units that add and remove features](../architecture/modules.md)).

## `install_prereq`: install the prerequisite packages

```console
$ ./contrib/scripts/install_prereq install 2>&1 | tail -n 3
#############################################
## install completed successfully
#############################################
```

`install_prereq` detects the distribution and installs the prerequisite packages together. On Debian-based systems it installs `aptitude` first and then installs the missing packages with `aptitude`. On Red Hat-based systems it uses `yum`, and on SUSE-based systems, Gentoo, and Arch it uses the package manager of each. On Debian 13, about 400 packages including dependencies were installed, and the script finished without errors. With the argument `minimal`, it installs only the minimum needed to generate the build tools and do a basic build.

**If you run `install` when every prerequisite package is already installed, it prints nothing and exits with status 1.** When there is nothing to install, the last `grep` in the script finds nothing and returns exit status 1, and `set -e` stops the script. It is not a failure. When you call it from a shell script, do not mistake this exit status for one.

## `./configure`: create the build configuration

```console
$ wget -q https://downloads.asterisk.org/pub/telephony/asterisk/asterisk-24.0.0.tar.gz
$ tar xzf asterisk-24.0.0.tar.gz
$ cd asterisk-24.0.0
$ ./configure 2>&1 | tail -n 3
checking for libedit... no
checking for history_init in -ledit... no
configure: error: *** Please install the 'libedit' development package.
```

When a prerequisite is missing, `./configure` names the missing library and stops. The output above is from a container with only the build tools, `wget`, `bzip2`, and `patch` installed, and it says that the development package of `libedit` is missing. The build cannot go on without `libedit`, `uuid`, `sqlite3`, and `jansson`. `jansson` must be 2.11 or later, and adding `./configure --with-jansson-bundled` uses the copy bundled with the source.

In an environment with all the prerequisites, `./configure` ends with the following output.

```console
$ ./configure 2>&1 | tail -n 5
configure: Package configured for:
configure: OS type  : linux-gnu
configure: Host CPU : x86_64
configure: build-cpu:vendor:os: x86_64 : pc : linux-gnu :
configure: host-cpu:vendor:os: x86_64 : pc : linux-gnu :
```

`./configure` also downloads the source of the bundled PJSIP (pjproject) from the internet and prepares to build it. The download needs network access and `wget` (`fetch` on the BSDs). When other libraries (`libssl` for TLS, `libsrtp2` for SRTP, `unixODBC` for ODBC, and so on) are missing, `./configure` does not stop. The modules of that feature are just not built. If you intend to use TLS or ODBC, make sure the corresponding packages are installed before you build.

## `make menuselect`: select the modules to build

```console
$ make menuselect.makeopts 2>&1 | tail -n 2
menuselect/menuselect --check-deps menuselect.makeopts
menuselect/menuselect --check-deps menuselect.makeopts
$ grep -E '^MENUSELECT_(CORE_SOUNDS|MOH|EXTRA_SOUNDS)=' menuselect.makeopts
MENUSELECT_CORE_SOUNDS=CORE-SOUNDS-EN-GSM
MENUSELECT_MOH=MOH-OPSOUND-WAV
MENUSELECT_EXTRA_SOUNDS=
$ menuselect/menuselect --enable CORE-SOUNDS-EN-ULAW --enable CORE-SOUNDS-JA-ULAW --enable MOH-OPSOUND-ULAW menuselect.makeopts
$ grep -E '^MENUSELECT_(CORE_SOUNDS|MOH|EXTRA_SOUNDS)=' menuselect.makeopts
MENUSELECT_CORE_SOUNDS=CORE-SOUNDS-EN-ULAW CORE-SOUNDS-EN-GSM CORE-SOUNDS-JA-ULAW
MENUSELECT_MOH=MOH-OPSOUND-WAV MOH-OPSOUND-ULAW
MENUSELECT_EXTRA_SOUNDS=
```

`make menuselect` opens a selection screen in the terminal. There you choose the modules to build and the sound packages to download during `make install`. Your choices are saved in `menuselect.makeopts`. To choose without opening the screen, pass `--enable` and `--disable` to `menuselect/menuselect`. The example above adds the English and Japanese sounds (in µ-law format) and music on hold in µ-law format.

`menuselect.makeopts` is written in opposite ways depending on the category. A sound category (such as `MENUSELECT_CORE_SOUNDS`) lists what to download. A module category (such as `MENUSELECT_APPS`) lists what not to build. For example, `chan_dahdi` appears in `MENUSELECT_CHANNELS` because the DAHDI library is not installed.

The default sounds are English in GSM format, and the default music on hold is in WAV format. If your phones talk in `ulaw`, having the sounds in `ulaw` format saves a conversion on every playback. The sounds are downloaded during `make install`. In this build the sounds were 30 MB and the music on hold 26 MB.

## `make` and `make install`

```console
$ time make -j8 2>&1 | tail -n 8
   [LD] res_rtp_asterisk.o -> res_rtp_asterisk.so
Building Documentation For: channels pbx apps codecs formats cdr cel bridges funcs tests main res addons
 +--------- Asterisk Build Complete ---------+
 + Asterisk has successfully been built, and +
 + can be installed by running:              +
 +                                           +
 +                make install               +
 +-------------------------------------------+

real	3m14.676s
user	13m34.829s
sys	1m27.346s
$ make install 2>&1 | tail -n 22
 + Asterisk has successfully been installed. +
 + If you would like to install the sample   +
 + configuration files (overwriting any      +
 + existing config files), run:              +
 +                                           +
 + For generic reference documentation:      +
 +    make samples                           +
 +                                           +
 + For a sample basic PBX:                   +
 +    make basic-pbx                         +
 +                                           +
 +                                           +
 +-----------------  or ---------------------+
 +                                           +
 + You can go ahead and install the asterisk +
 + program documentation now or later run:   +
 +                                           +
 +               make progdocs               +
 +                                           +
 + **Note** This requires that you have      +
 + doxygen installed on your local system    +
 +-------------------------------------------+
$ asterisk -V
Asterisk 24.0.0
```

`make` took 3 minutes 14 seconds (built in parallel with `-j8`). By default the result goes under `/usr`: the `asterisk` executable in `/usr/sbin`, the modules in `/usr/lib/asterisk/modules`, and the sounds in `/var/lib/asterisk/sounds`. To change the location, use `./configure --prefix=`. `make install` does not install configuration files. The next step, `make samples`, does.

## `make samples`: install the sample configuration files

```console
$ make samples 2>&1 | tail -n 4
Installing file phoneprov/000000000000.cfg
Installing file phoneprov/polycom.xml
Installing file phoneprov/polycom_line.xml
Installing file phoneprov/snom-mac.xml
$ ls /etc/asterisk | wc -l
106
$ echo '; a line that alice added' >> /etc/asterisk/extensions.conf
$ make samples OVERWRITE=n 2>&1 | grep 'extensions.conf'
Skipping config file configs/samples/extensions.conf.sample
$ make samples 2>&1 | grep 'extensions.conf'
Installing file configs/samples/extensions.conf.sample
$ ls /etc/asterisk | grep extensions.conf
extensions.conf
extensions.conf.old
```

`make samples` puts the samples from `configs/samples` in `/etc/asterisk` under names without `.sample`. That created 106 files. The samples mostly explain the settings, and you read them as templates for the configuration you will use.

**`make samples` renames an existing file of the same name to `.old` and then overwrites it.** In the example above, the `extensions.conf` with the added line was moved aside to `extensions.conf.old`, and the file went back to the sample contents. Run on a PBX that is already configured, it puts the configuration back to its initial state. To keep existing files and install only the missing ones, use `make samples OVERWRITE=n` (existing files are skipped with the message `Skipping config file`).

Apart from the samples, `make basic-pbx` installs a template configuration for a small PBX at a fictional company (Super Awesome Company). This book writes its configuration from scratch, so it does not use `make basic-pbx`. Asterisk is now installed. [Starting Asterisk and checking that it works](start.md) describes how to run it.
