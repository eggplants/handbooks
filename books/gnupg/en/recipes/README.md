# Recipes

So far, every operation has involved typing `gpg` directly. In practice, `gpg` is more often called by other tools than typed by hand. Typical cases are Git signing commits, a download procedure that checks the signature of the files you fetch, and a backup script.

In every example, it is `gpg` that actually signs or encrypts. When something does not work through another tool, try the same operation with `gpg` alone. That makes it easier to tell whether the problem is on the `gpg` side.
