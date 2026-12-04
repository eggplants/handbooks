# How tool versions are decided

When you write `node = "24"` in `mise.toml`, which Node.js actually runs? It might be 24.22.3, or it might be 24.15.0, which you installed six months ago. On a colleague's machine it might be yet another version. That is because `24` is not a value that points to one version. It is a request to mise.

The mise documentation calls the value you write in the config a version request, and distinguishes it from the version that is actually used.

A request can be written in more than one config file. mise walks up from the current directory through its parents, looks at the global config last, and uses the request from the file closest to the current directory. Once the request to use is settled, mise checks the following, in order, to arrive at a single version.

![From a version request, mise checks the lockfile, the installed versions, and the backend, in that order, to arrive at one version](../images/version-resolution.svg)

1. If the lockfile (`mise.lock`) has a record for the request, the version is the recorded one.
2. If any installed version matches the request, mise uses it.
3. If neither applies, mise asks the tool's source (the backend) for its published versions and selects one that matches the request.

Because of the second step, your environment does not change on its own when a newer version is published. An environment where you wrote `node = "24"` and installed 24.22.3 keeps using 24.22.3 after 24.23.0 is published. It is updated only when you run `mise upgrade`.

Conversely, without the first step, versions differ from machine to machine. Someone who has just cloned the project has nothing that matches in the second step, so the third step picks that day's latest. To keep a team on the same version, commit the lockfile.
