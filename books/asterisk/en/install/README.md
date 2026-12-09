# Installing Asterisk

If `apt install asterisk` gets you Asterisk, that is the quickest way. But Debian 13 has no `asterisk` package, and what Ubuntu 24.04 and Fedora 44 had were 20.6.0 and 18.26.4. To use series 24, the LTS, the only way is to build from source.

Building looks like a lot of work, but the steps are mostly fixed. Install the prerequisite packages, decide what to build with `./configure` and `make menuselect`, then build and install with `make` and `make install`. Once you install the sample configuration files and start Asterisk with the privileges of the `asterisk` user, you can check from the CLI that it works.
