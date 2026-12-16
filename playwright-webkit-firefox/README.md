# Playwright WebKit and Firefox

[![Docker Image Version](https://img.shields.io/docker/v/lohn/sbx-kit-playwright-webkit-firefox)](https://hub.docker.com/r/lohn/sbx-kit-playwright-webkit-firefox)
[![Docker Image Size](https://img.shields.io/docker/image-size/lohn/sbx-kit-playwright-webkit-firefox)](https://hub.docker.com/r/lohn/sbx-kit-playwright-webkit-firefox)

Add the Linux libraries that Playwright needs to launch WebKit and Firefox.

## Configuration

Your workload or another mixin must provide `playwright`. Add this image
to the existing `kits` list in your project's `sbxenv.yaml`.

```yaml
kits:
  - docker.io/lohn/sbx-kit-playwright-webkit-firefox:1.0.1
```

The kit installs system libraries at sandbox creation. Download the browser
binaries before you launch them for the first time.

## Download browsers

For the global Playwright CLI, keep `PLAYWRIGHT_BROWSERS_PATH` set to
`/opt/ms-playwright` and run the command for each browser you need.

```sh
playwright install webkit
playwright install firefox
```

Each Playwright release expects specific browser revisions. If your project
pins Playwright, use its CLI instead. Run `npx playwright install webkit firefox`
in a Node.js project or `python -m playwright install webkit firefox` in a
Python virtual environment.

Run headless unless you supply a display server. Playwright uses a patched
Firefox build, and WebKit on Linux can render pages differently from Safari
on macOS or iOS.
