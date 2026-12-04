# Overview

When you move from npm to pnpm, the first worry is probably whether your current project will keep working. The starting point is the same as with npm. pnpm reads the same `package.json` and fetches packages from the same npm registry, so even a project created with npm gets its `node_modules` when you run `pnpm install`.

The differences are in how pnpm stores the packages it fetches and in how much it allows by default. It keeps one copy of each package's files on the machine and links to it, runs only the build scripts of dependencies you have allowed, and does not pick versions that were published less than a day ago. When people coming from npm get confused, it is usually over one of these three.

pnpm 12 is a single executable and does not need Node.js to run itself. You can install pnpm first on a machine without Node.js and let pnpm install the Node.js that your project uses.
