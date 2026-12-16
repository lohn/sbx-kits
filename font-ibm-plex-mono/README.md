# IBM Plex Mono

[![Docker Image Version](https://img.shields.io/docker/v/lohn/sbx-kit-font-ibm-plex-mono)](https://hub.docker.com/r/lohn/sbx-kit-font-ibm-plex-mono)
[![Docker Image Size](https://img.shields.io/docker/image-size/lohn/sbx-kit-font-ibm-plex-mono)](https://hub.docker.com/r/lohn/sbx-kit-font-ibm-plex-mono)

Use this monospaced family for code and terminal output. The kit includes
16 TrueType files covering eight weights from Thin to Bold, each with an
upright and an italic style.

## Configuration

Add these images to the existing `kits` list in `sbxenv.yaml`. Include
[Fontconfig](../fontconfig/) once, even if you use several font kits.

```yaml
kits:
  - docker.io/lohn/sbx-kit-font-ibm-plex-mono:2.5.0
  - docker.io/lohn/sbx-kit-fontconfig:1.0.1
```

To [pin this kit revision](../README.md#choosing-a-tag), use
`docker.io/lohn/sbx-kit-font-ibm-plex-mono:2.5.0-1`.

The image tag follows the [IBM Plex package release](https://github.com/IBM/plex/releases/tag/%40ibm/plex-mono%402.5.0)
(`2.5.0`). The font files report version `2.005`.

## Use the font

```css
code { font-family: "IBM Plex Mono", monospace; }
```

Run `fc-match "IBM Plex Mono"` to check that Fontconfig selects
`IBMPlexMono-Regular.ttf`. For applications that load a font by path,
use the files in `/usr/local/share/fonts/ibm-plex-mono/`.

The fonts are licensed under the SIL Open Font License 1.1. The directory
includes a copy of the license in `LICENSE.txt`.
