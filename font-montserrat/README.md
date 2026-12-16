# Montserrat

[![Docker Image Version](https://img.shields.io/docker/v/lohn/sbx-kit-font-montserrat)](https://hub.docker.com/r/lohn/sbx-kit-font-montserrat)
[![Docker Image Size](https://img.shields.io/docker/image-size/lohn/sbx-kit-font-montserrat)](https://hub.docker.com/r/lohn/sbx-kit-font-montserrat)

The kit includes 18 OpenType files covering nine weights from Thin to Black,
each with an upright and an italic style.

## Configuration

Add these images to the existing `kits` list in `sbxenv.yaml`. Include
[Fontconfig](../fontconfig/) once, even if you use several font kits.

```yaml
kits:
  - docker.io/lohn/sbx-kit-font-montserrat:9.000
  - docker.io/lohn/sbx-kit-fontconfig:1.0.1
```

To [pin this kit revision](../README.md#choosing-a-tag), use
`docker.io/lohn/sbx-kit-font-montserrat:9.000-1`.

## Use the font

```css
h1 { font-family: "Montserrat", sans-serif; }
```

Run `fc-match "Montserrat"` to check that Fontconfig selects
`Montserrat-Regular.otf`. For applications that load a font by path,
use the files in `/usr/local/share/fonts/montserrat/`.

The fonts are licensed under the SIL Open Font License 1.1. The directory
includes a copy of the license in `LICENSE.txt`.
