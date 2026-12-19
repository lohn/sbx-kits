# Node.js

[![Docker Image Version](https://img.shields.io/docker/v/lohn/sbx-kit-nodejs)](https://hub.docker.com/r/lohn/sbx-kit-nodejs)
[![Docker Image Size](https://img.shields.io/docker/image-size/lohn/sbx-kit-nodejs)](https://hub.docker.com/r/lohn/sbx-kit-nodejs)

Install Node.js and npm from the Docker Hardened Images (DHI) Debian
packages at sandbox creation.

## Configuration

Add the Node.js image to the `kits` list in your project's `sbxenv.yaml`.
The workload must provide `apt-get`.

```yaml
kits:
  - docker.io/lohn/sbx-kit-nodejs:1.0.0
```

The kit installs Node.js 26 by default. Set the `nodeVersion` argument to
`22`, `24` or `26` to choose another major version. Each major version is a
separate DHI package (`nodejs-22`, `nodejs-24` or `nodejs-26`), and installing
one replaces any other. If `npm` or `npx` is missing, the kit also
installs the DHI `npm` package. An existing npm, such as one from the
`npm-12` package, is kept. The
installed minor and patch releases are the latest available at sandbox creation.

The kit allows only the package hosts it installs from. To install packages
from the npm registry, allow `registry.npmjs.org` in the sandbox network policy.

## Check the installation

```sh
node --version
npm --version
```

With the default argument, `node --version` should print a `v26.` release.
