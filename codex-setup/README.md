# Codex Setup

[![Docker Image Version](https://img.shields.io/docker/v/lohn/sbx-kit-codex-setup)](https://hub.docker.com/r/lohn/sbx-kit-codex-setup)
[![Docker Image Size](https://img.shields.io/docker/image-size/lohn/sbx-kit-codex-setup)](https://hub.docker.com/r/lohn/sbx-kit-codex-setup)

Keep Codex prompt history on the host in a separate directory for each
sandbox name. The kit also updates the CLI and refreshes configured
Git plugin marketplaces when the sandbox is created.

## Configuration

Your workload or another mixin must provide `codex`. Add this image to
the existing `kits` list in your project's `sbxenv.yaml`.

```yaml
kits:
  - docker.io/lohn/sbx-kit-codex-setup:1.0.1
```

The image tag pins the setup instructions. At sandbox creation, the `agent`
user runs `codex update` and `codex plugin marketplace upgrade`.
Allow network access to the Codex update service and your marketplaces.

## Prompt history

The kit links `~/.codex/history.jsonl` to a file on the host. Inside the
sandbox, the mounted file is available at
`/home/agent/codex-history-jsonl/$SANDBOX_NAME/history.jsonl`.

Reusing a sandbox name restores its prompt history as long as the host
file exists. Prompts can contain sensitive information. The kit leaves
session transcripts in their original location.

If `~/.codex/history.jsonl` already exists, setup proceeds only when it is
a symlink to the expected file. Back up any existing history before
replacing a conflicting file or link.
