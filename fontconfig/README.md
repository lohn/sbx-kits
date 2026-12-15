# Fontconfig

Index fonts from all your font kits at sandbox creation. Use `fc-list` to
list available families and `fc-match` to check which font an application
using Fontconfig will select.

## Configuration

Add the Fontconfig image to the `kits` list in your project's `sbxenv.yaml`.
One entry covers all font kits. This example pairs it with
[IBM Plex Mono](../font-ibm-plex-mono/).

```yaml
kits:
  - ghcr.io/lohn/sbx-kit-font-ibm-plex-mono:2.5.0
  - ghcr.io/lohn/sbx-kit-fontconfig:1.0.0
```

The workload must provide `apt-get`. At sandbox creation, the kit installs the
`fontconfig` package only if `fc-cache` is missing. It always runs `fc-cache -f`
to rebuild the cache, even when another kit has already installed the tools.

## Check a font

```sh
fc-list : family | sort -u
fc-match "IBM Plex Mono"
```

With the example above, the second command should select
`IBMPlexMono-Regular.ttf`. Check the filename and family in the output because
`fc-match` can return a fallback when the requested font is missing.
