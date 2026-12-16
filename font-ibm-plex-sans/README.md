# IBM Plex Sans

[![Docker Image Version](https://img.shields.io/docker/v/lohn/sbx-kit-font-ibm-plex-sans)](https://hub.docker.com/r/lohn/sbx-kit-font-ibm-plex-sans)
[![Docker Image Size](https://img.shields.io/docker/image-size/lohn/sbx-kit-font-ibm-plex-sans)](https://hub.docker.com/r/lohn/sbx-kit-font-ibm-plex-sans)

Use this proportional family for body text and interfaces. The kit includes
16 TrueType files covering eight weights from Thin to Bold, each with an
upright and an italic style.

## Configuration

Add these images to the existing `kits` list in `sbxenv.yaml`. Include
[Fontconfig](../fontconfig/) once, even if you use several font kits.

```yaml
kits:
  - docker.io/lohn/sbx-kit-font-ibm-plex-sans:1.3.6
  - docker.io/lohn/sbx-kit-fontconfig:1.0.1
```

To [pin this kit revision](../README.md#choosing-a-tag), use
`docker.io/lohn/sbx-kit-font-ibm-plex-sans:1.3.6-1`.

The image tag follows the [IBM Plex package release](https://github.com/IBM/plex/releases/tag/%40ibm/plex-sans%401.3.6)
(`1.3.6`). The font files report version `3.006`.

## Use the font

```css
body { font-family: "IBM Plex Sans", sans-serif; }
```

Run `fc-match "IBM Plex Sans"` to check that Fontconfig selects
`IBMPlexSans-Regular.ttf`. For applications that load a font by path,
use the files in `/usr/local/share/fonts/ibm-plex-sans/`.

The fonts are licensed under the SIL Open Font License 1.1. The directory
includes a copy of the license in `LICENSE.txt`.
