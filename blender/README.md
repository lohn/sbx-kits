# Blender

Run Blender 5.2 LTS in background mode for rendering and Python scripting.
The kit supports **Linux x86-64 only**.

## Configuration

Add this image to the existing `kits` list in your project's `sbxenv.yaml`.

```yaml
kits:
  - ghcr.io/lohn/sbx-kit-blender:5.2.5
```

To [pin this kit revision](../README.md#choosing-a-tag), use
`ghcr.io/lohn/sbx-kit-blender:5.2.5-0`.

The image includes Blender in `/opt/blender`. Sandbox creation installs the
required X11 and OpenGL libraries through APT.

## Run a background job

Check the Blender version from inside the sandbox.

```sh
blender --background --factory-startup --python-expr 'import bpy; print(bpy.app.version_string)'
```

To render frame 1 of an existing project, run
`blender --background scene.blend --render-frame 1`.

The kit sets `BLENDER_USER_RESOURCES` to `$WORKSPACE_DIR/.blender`. Add
`.blender/` to your project's `.gitignore` to keep local settings out of Git.

Blender is distributed under GPL-3.0-or-later. See
`/opt/blender/license/license.md` for bundled component notices.
