# libatomic1

[![Docker Image Version](https://img.shields.io/docker/v/lohn/sbx-kit-libatomic1)](https://hub.docker.com/r/lohn/sbx-kit-libatomic1)
[![Docker Image Size](https://img.shields.io/docker/image-size/lohn/sbx-kit-libatomic1)](https://hub.docker.com/r/lohn/sbx-kit-libatomic1)

Install the GCC atomic operations runtime library `libatomic.so.1`.
Minimal Debian images omit it, so official Node.js builds such as those
installed by mise fail to start with this error.

```text
error while loading shared libraries: libatomic.so.1: cannot open shared object file
```

## Configuration

Add the libatomic1 image to the `kits` list in your project's `sbxenv.yaml`.
The workload must provide `apt-get`.

```yaml
kits:
  - docker.io/lohn/sbx-kit-libatomic1:1.0.0
```

The kit installs the `libatomic1` package at sandbox creation and refreshes
the dynamic linker cache.

## Check the library

```sh
ldconfig -p | grep libatomic.so.1
```

The output should list `libatomic.so.1`.
