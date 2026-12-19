# Contributing to sbx-kits

## Change or add a kit

Edit `<kit>/<kit>-mixin.yaml` to change a kit's metadata, requirements, or
setup commands. For kits that bundle files, edit `<kit>/<kit>-mixin.dockerfile`
to change how the image is built.

For a new kit, use a lowercase directory name with hyphens between words,
such as `font-noto-sans-jp`. Add a [release strategy](#versioning) in
`<kit>/release.toml` and set the initial `version` in the kit YAML.

Keep the [kit list](README.md#kits) and the kit's README in sync with
user-facing changes. Include prerequisites, a Docker Hub image example for
`sbxenv.yaml`, and a way to verify the result inside the sandbox.
Each kit release updates the README and short description on Docker Hub.
README-only changes appear there with the kit's next release.
Keep the descriptor's `description` within 100 bytes.

## Commit messages

Follow [Conventional Commits](https://www.conventionalcommits.org/en/v1.0.0/).
Write the first line as `type: description` or `type(scope): description`.
Use the kit name as the scope when a change affects one kit.

```text
feat(blender): add support for headless rendering
fix(fontconfig): refresh the cache when fontconfig is already installed
docs: explain how to pin a kit revision
chore(deps): update the Noto Sans fonts
```

For a breaking change, add `!` before the colon or include a
`BREAKING CHANGE:` footer. Explain how users can migrate.

## Run the checks

Use [mise](https://mise.jdx.dev/) and Python 3.11 or later from the repository root.

```sh
mise install
mise run format
mise run check
```

For GitHub API checks in zizmor, run `GH_TOKEN="$(gh auth token)" mise run check`
with an authenticated GitHub CLI. On minimal Debian images, install
`libatomic1` if Node.js cannot load `libatomic.so.1`.

## Test a local checkout

Clone this repository alongside the project where you want to test a kit.
Run this command from the project root.

```sh
git clone https://github.com/lohn/sbx-kits.git ../sbx-kits
```

In the project's `sbxenv.yaml`, replace the image for each kit under test
with its directory. Keep the workload and any required kits. This example
uses local copies of Noto Sans JP and Fontconfig.

```yaml
schemaVersion: '1'
name: font-demo
agent: shell
workspace: .
kits:
  - docker.io/sbx/shell:1.1.0
  - ../sbx-kits/font-noto-sans-jp
  - ../sbx-kits/fontconfig
```

Create a new sandbox and run the example from the kit's README. For the
configuration above, `fc-match "Noto Sans JP"` should select
`NotoSansCJKjp-Regular.otf`.

## Update a bundled product

For Blender or a font, set `args.version.default` in the kit YAML to the
upstream version. Keep it quoted to preserve digits such as the zeros in
`2.004` and `9.000`. The release PR sets the kit revision. Keep the
`provides` entry at the upstream version alone.

Update `args.checksum.default` in the same change. Use the SHA-256 of the
exact archive that the Dockerfile downloads, written as 64 lowercase
hexadecimal digits.

Keep Blender on the [5.2 LTS series](https://download.blender.org/release/Blender5.2/).
After editing the version, run the same command as Renovate to copy the
Linux x64 checksum from Blender's published `.sha256` file.

```sh
mise exec -- bash blender/update-blender-checksum.sh
```

| Font                | Version and archive                                                                             |
| ------------------- | ----------------------------------------------------------------------------------------------- |
| IBM Plex            | Use the package version in the GitHub tag. For example, `@ibm/plex-sans@1.3.6` maps to `1.3.6`. |
| Noto Sans JP and KR | Use the same release for both regions. Compute a separate checksum for each regional ZIP.       |
| Montserrat          | Use the numeric part of the Git tag and calculate the checksum of GitHub's source ZIP manually. |

Renovate proposes IBM Plex and Noto Sans updates when GitHub supplies
the expected ZIP's SHA-256. Review both regional checksums in a Noto Sans
pull request. GitHub does not publish a digest for Montserrat's source ZIP.

## Check dependency updates

Keep the `docker/sandbox-kit:3` frontend on v3 until the kit schema has
been reviewed for a major upgrade.

Run `mise run check:renovate` to validate the
[Renovate configuration](.github/renovate.json5). To preview available updates
locally, run this command from a committed checkout.

```sh
RENOVATE_GITHUB_COM_TOKEN="$(gh auth token)" LOG_LEVEL=debug \
  mise exec -- renovate --platform=local --dry-run=lookup
```

## Versioning

Set `versioning-strategy` in each kit's `release.toml`. For example,
[Blender](blender/release.toml) uses the following settings.

```toml
versioning-strategy = 'upstream-revision'
major-tag = false
```

- **`upstream-revision`** applies to Blender and fonts. Use
  `version: '${{ kit.args.version }}-0'` in the initial descriptor. A kit
  change increments the revision from `5.2.5-0` to `5.2.5-1`. Updating the
  upstream version to `5.2.6` resets the revision to `5.2.6-0`.
- **`semver`** applies to setup kits, Fontconfig, libatomic1, Node.js, and Playwright. Start with
  `version: '1.0.0'`. A breaking change bumps the major version, a `feat`
  bumps the minor version, and other changes bump the patch version.
  The highest applicable bump wins.

Set `major-tag = false` for kits tied to a minor series. This omits the
major Docker tag while retaining the minor tag and `latest`.

The first release uses the version in the kit descriptor. After that,
[git-cliff](cliff.toml) reads commits since the kit's last Git tag.
Changed paths determine which kits are affected, so one commit can update
several kits. Changes limited to `README.md`, `CHANGELOG.md`, `release.toml`,
or `update-<kit>-checksum.sh` do not trigger a release.

For an existing kit, leave the top-level `version` and `CHANGELOG.md` to
the release workflow. Once your change lands on `main`, a single release
PR collects version and changelog updates for all affected kits. When
that PR merges, each kit gets its own Git tag, GitHub Release, and
[Docker Hub image tags](README.md#choosing-a-tag).

To see how your commits affect the next release, run `mise run release:preview`
in a checkout with full history and tags. The preview reads commits up to
`HEAD` and leaves the working tree unchanged.

### Requesting kit releases

Append a release directive to the squash commit title, for example
`ci: publish additional Docker tags [release: all]`. Keep the directive
when merging into `main`. A trailing PR number such as ` (#42)` is fine.

- `[release: all]` requests every kit.
- `[release: blender]` requests Blender.
- `[release: claude-setup, codex-setup]` requests both setup kits.

For long titles, put the directive on its own line in the squash commit
body. You can wrap the list after a comma. Keep each kit name intact.

```text
ci: update shared setup logic (#42)

[release: claude-setup,
 codex-setup]
```

Requests add to the kits selected by file changes. Unchanged kits get
a patch or revision bump. Kits with pending changes keep their normal
version bump. Each kit's release tag marks the request as handled.

For a rebuild without file changes, create an empty commit.

```sh
git commit --allow-empty -m "chore: release all kits"
```
