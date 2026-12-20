# mise install

[![Docker Image Version](https://img.shields.io/docker/v/lohn/sbx-kit-mise-install)](https://hub.docker.com/r/lohn/sbx-kit-mise-install)
[![Docker Image Size](https://img.shields.io/docker/image-size/lohn/sbx-kit-mise-install)](https://hub.docker.com/r/lohn/sbx-kit-mise-install)

Run `mise install` as `agent` in the workspace on every sandbox startup.
Startup waits for installation to finish.

## Configuration

Add this kit after a kit that provides `mise`. Allow the download hosts
needed by your tools in the sandbox network policy.

```yaml
kits:
  - docker.io/sbx/mise:2026.12.7-0
  - docker.io/lohn/sbx-kit-mise-install:1.0.0
```

By default, mise installs the tools in your project configuration.
To select specific tools, replace the last entry with a source and arguments.

```yaml
- source: docker.io/lohn/sbx-kit-mise-install:1.0.0
  args:
    tools: 'node@24 python@3.13'
    miseEnv: development
```

Both arguments are optional. Separate tool names or versions with spaces.
The kit sets `MISE_ENV` only for this install when `miseEnv` is nonempty.
Installing a version does not add it to your project configuration.

## Check the installation

Run `mise ls --installed` inside the sandbox to check the installed versions.
