# Blender

[![Docker Image Version](https://img.shields.io/docker/v/lohn/sbx-kit-blender)](https://hub.docker.com/r/lohn/sbx-kit-blender)
[![Docker Image Size](https://img.shields.io/docker/image-size/lohn/sbx-kit-blender)](https://hub.docker.com/r/lohn/sbx-kit-blender)

Run Blender 5.2 LTS in background mode for rendering and Python scripting.
The kit supports **Linux x86-64 only**.

## Configuration

Add this image to the existing `kits` list in your project's `sbxenv.yaml`.

```yaml
kits:
  - docker.io/lohn/sbx-kit-blender:5.2.5
```

To [pin this kit revision](../README.md#choosing-a-tag), use
`docker.io/lohn/sbx-kit-blender:5.2.5-1`.

The image includes Blender in `/opt/blender`. Sandbox creation installs the
required X11 and OpenGL libraries through APT.

## Run a background job

Check the Blender version from inside the sandbox.

```sh
blender --background --factory-startup --python-expr 'import bpy; print(bpy.app.version_string)'
```

To render frame 1 of an existing project, run
`blender --background scene.blend --render-frame 1`.

## User resources

The kit mounts a host directory at `/home/agent/blender` and sets
[`BLENDER_USER_RESOURCES`](https://docs.blender.org/manual/en/5.2/advanced/blender_directory_layout.html)
to `/home/agent/blender/$SANDBOX_NAME/5.2`. The last directory comes from
Blender's major and minor version numbers. Patch updates and sandboxes
recreated with the same name reuse your preferences, presets and extensions.

Sandboxes using this kit share the mount and can access each other's directories.

## License

Blender is distributed under GPL-3.0-or-later. See
`/opt/blender/license/license.md` for bundled component notices.
