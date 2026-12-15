# Noto Sans JP

Use `Noto Sans JP` for Japanese text in Regular and Bold. Fontconfig
maps that name to `Noto Sans CJK JP`, the family name in the
[upstream OpenType files](https://github.com/notofonts/noto-cjk/releases/tag/Sans2.004).

## Configuration

Add these images to the existing `kits` list in `sbxenv.yaml`. Include
[Fontconfig](../fontconfig/) once, even if you use several font kits.

```yaml
kits:
  - ghcr.io/lohn/sbx-kit-font-noto-sans-jp:2.004
  - ghcr.io/lohn/sbx-kit-fontconfig:1.0.0
```

To [pin this kit revision](../README.md#choosing-a-tag), use
`ghcr.io/lohn/sbx-kit-font-noto-sans-jp:2.004-0`.

## Use the font

```css
:lang(ja) { font-family: "Noto Sans JP", sans-serif; }
```

Run `fc-match "Noto Sans JP"` to check that Fontconfig selects
`NotoSansCJKjp-Regular.otf`. For applications that load a font by path,
use the files in `/usr/local/share/fonts/noto-sans-jp/`.

The fonts are licensed under the SIL Open Font License 1.1. The directory
includes a copy of the license in `LICENSE.txt`.
