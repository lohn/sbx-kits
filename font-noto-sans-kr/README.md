# Noto Sans KR

[![Docker Image Version](https://img.shields.io/docker/v/lohn/sbx-kit-font-noto-sans-kr)](https://hub.docker.com/r/lohn/sbx-kit-font-noto-sans-kr)
[![Docker Image Size](https://img.shields.io/docker/image-size/lohn/sbx-kit-font-noto-sans-kr)](https://hub.docker.com/r/lohn/sbx-kit-font-noto-sans-kr)

Use `Noto Sans KR` for Korean text in Regular and Bold. Fontconfig
maps that name to `Noto Sans CJK KR`, the family name in the
[upstream OpenType files](https://github.com/notofonts/noto-cjk/releases/tag/Sans2.004).

## Configuration

Add these images to the existing `kits` list in `sbxenv.yaml`. Include
[Fontconfig](../fontconfig/) once, even if you use several font kits.

```yaml
kits:
  - docker.io/lohn/sbx-kit-font-noto-sans-kr:2.004
  - docker.io/lohn/sbx-kit-fontconfig:1.0.1
```

To [pin this kit revision](../README.md#choosing-a-tag), use
`docker.io/lohn/sbx-kit-font-noto-sans-kr:2.004-1`.

## Use the font

```css
:lang(ko) { font-family: "Noto Sans KR", sans-serif; }
```

Run `fc-match "Noto Sans KR"` to check that Fontconfig selects
`NotoSansCJKkr-Regular.otf`. For applications that load a font by path,
use the files in `/usr/local/share/fonts/noto-sans-kr/`.

The fonts are licensed under the SIL Open Font License 1.1. The directory
includes a copy of the license in `LICENSE.txt`.
