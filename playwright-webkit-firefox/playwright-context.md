## WebKit and Firefox for Playwright

The Playwright kit provides the global CLI, Chromium and its headless shell.
This kit adds the system libraries for WebKit and Firefox. Download either browser before first use.

- Run `playwright install webkit` or `playwright install firefox` for the global CLI.
  Keep `PLAYWRIGHT_BROWSERS_PATH` set to `/opt/ms-playwright`.
- Each Playwright release expects specific browser revisions. If a project pins its own version,
  use the project's CLI to install the matching browsers. For example, run `npx playwright install webkit`
  in a Node.js project or `python -m playwright install firefox` in a Python virtual environment.
- Use `webkit.launch()` to check WebKit rendering on Linux. Safari on macOS and iOS may behave differently.
  Use `firefox.launch()` for Playwright's patched Firefox build.
- Run headless unless you supply a display server. Video playback in WebKit depends on the installed GStreamer codecs.
