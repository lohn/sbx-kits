# sbx-kits

These [Docker Sandbox kits](https://github.com/docker/sandbox-kit-spec) add
fonts, Blender, Node.js, browser libraries, and persistent prompt history to Debian 13
workloads based on Docker Hardened Images (DHI).

All kits are mixins. They support Linux amd64 and arm64, except for
Blender, which runs on amd64 only.

## Kits

Select a kit for its prerequisites, image tag, and usage examples.

| Kit                                                     | What it adds                                                                                   |
| ------------------------------------------------------- | ---------------------------------------------------------------------------------------------- |
| [blender](blender/)                                     | Blender 5.2 LTS for headless rendering and scripting, with user settings stored on the host.   |
| [claude-setup](claude-setup/)                           | Host storage for Claude Code prompt history, plus CLI and plugin marketplace updates.          |
| [codex-setup](codex-setup/)                             | Host storage for Codex prompt history, plus CLI and Git plugin marketplace updates.            |
| [font-ibm-plex-mono](font-ibm-plex-mono/)               | IBM Plex Mono from Thin to Bold, with italics.                                                 |
| [font-ibm-plex-sans](font-ibm-plex-sans/)               | IBM Plex Sans from Thin to Bold, with italics.                                                 |
| [font-montserrat](font-montserrat/)                     | Montserrat from Thin to Black, with italics.                                                   |
| [font-noto-sans-jp](font-noto-sans-jp/)                 | Noto Sans JP Regular and Bold for Japanese text.                                               |
| [font-noto-sans-kr](font-noto-sans-kr/)                 | Noto Sans KR Regular and Bold for Korean text.                                                 |
| [fontconfig](fontconfig/)                               | Font discovery tools and a refreshed system font cache.                                        |
| [libatomic1](libatomic1/)                               | The GCC atomic operations library that Node.js builds such as those from mise need.            |
| [mise-install](mise-install/)                           | Project tools or selected tool versions installed with mise on every startup.                  |
| [nodejs](nodejs/)                                       | Node.js 22, 24 or 26 from the DHI Debian packages, plus npm if it is missing.                  |
| [playwright-webkit-firefox](playwright-webkit-firefox/) | System libraries for Playwright's WebKit and Firefox builds. Download the browsers separately. |

## Use a published kit

Add the Docker Hub images to the existing `kits` list
in your project's `sbxenv.yaml`. Keep the workload entry. If you combine
several font kits, include [Fontconfig](fontconfig/) only once.

This example sets up a shell sandbox with Japanese fonts.

```yaml
schemaVersion: '1'
name: font-demo
agent: shell
workspace: .
kits:
  - docker.io/sbx/shell:1.1.0
  - docker.io/lohn/sbx-kit-font-noto-sans-jp:2.004
  - docker.io/lohn/sbx-kit-fontconfig:1.0.1
```

After creating the sandbox, run `fc-match "Noto Sans JP"` inside it.
The output should name `NotoSansCJKjp-Regular.otf`. A different file may
indicate that Fontconfig selected a fallback.

### Choosing a tag

Use `latest` to follow the newest release of a kit. For example, a
`1.0.1` release also updates `1.0` and `1` for users who want to stay
within the same minor or major version. Blender tracks the 5.2 LTS
series, so it publishes `5.2` and `latest` without a `5` tag.

For Blender and fonts, use the upstream version to follow kit fixes or
append a revision number to pin a specific build.

| Example tag                              | What you get                               |
| ---------------------------------------- | ------------------------------------------ |
| `docker.io/lohn/sbx-kit-blender:5.2.5`   | The latest kit revision for Blender 5.2.5. |
| `docker.io/lohn/sbx-kit-blender:5.2.5-0` | The first kit revision for Blender 5.2.5.  |
| `docker.io/lohn/sbx-kit-blender:5.2.5-1` | The second kit revision for Blender 5.2.5. |

When `5.2.5-1` is published, `5.2.5` points to that build and `5.2.5-0`
stays unchanged. Use `5.2` to follow Blender patch releases.

The setup, Fontconfig, libatomic1, Node.js, and Playwright kits use fixed tags such as `1.0.1`.
These tags pin the setup instructions. The versions of tools and packages
installed during sandbox creation can vary.

To find the release notes for a fixed image tag, look for `<kit>@<version>`
in [GitHub Releases](https://github.com/lohn/sbx-kits/releases). For example,
`docker.io/lohn/sbx-kit-blender:5.2.5-1` corresponds to `blender@5.2.5-1`.

## Verify a published image

Use the [GitHub CLI](https://cli.github.com/) to check that the image was
built by this repository's release workflow.

```sh
gh attestation verify oci://docker.io/lohn/sbx-kit-blender:5.2.5-1 \
  --repo lohn/sbx-kits \
  --signer-workflow lohn/sbx-kits/.github/workflows/release.yaml
```

The command fetches the signed attestation from GitHub. Add
`--bundle-from-oci` to fetch it from Docker Hub instead. For images copied
from GitHub Container Registry, the signed statement retains the original
image name. The digest is the same on both registries.

BuildKit generates SLSA provenance and an SPDX software bill of materials
(SBOM) for each platform. The SBOM covers the image at build time.
Sandbox creation may install additional packages.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) to add a kit, test changes locally,
or preview how your commits affect kit versions.

## License

The [MIT License](LICENSE.txt) covers the kit definitions, scripts, and
documentation. Third-party software and fonts retain their own licenses.
