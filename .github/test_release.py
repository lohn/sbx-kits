"""Test release planning and image publication without publishing to GitHub."""

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class ReleaseTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.repo = Path(tmp.name)
        self.env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        self.git("init", "-q", "-b", "main")
        self.output = self.repo / ".git" / "step-output"
        self.env["GITHUB_OUTPUT"] = str(self.output)
        self.git("config", "user.name", "Release test")
        self.git("config", "user.email", "release@example.invalid")
        self.git("config", "commit.gpgsign", "false")
        self.git("config", "tag.gpgsign", "false")
        shutil.copy(ROOT / "cliff.toml", self.repo)
        self.add_kit("fontconfig")
        self.add_kit("blender", "5.2.5")
        self.add_kit("font-noto-sans-jp", "2.004")
        self.add_kit("font-montserrat", "9.000")
        self.commit("feat: add kits")

    def add_kit(self, kit, upstream=None):
        directory = self.repo / kit
        directory.mkdir()
        strategy = "upstream-revision" if upstream else "semver"
        descriptor = "version: '1.0.0'\n"
        if upstream:
            descriptor = "version: '${{ kit.args.version }}-0'\n"
            descriptor += f"args:\n  version:\n    default: '{upstream}'\n"
        (directory / f"{kit}-mixin.yaml").write_text(descriptor)
        (directory / "release.toml").write_text(f"versioning-strategy = '{strategy}'\n")

    def git(self, *args):
        return subprocess.check_output(
            ["git", *args], cwd=self.repo, env=self.env, text=True
        ).strip()

    def commit(self, message):
        self.git("add", ".")
        self.git("commit", "-qm", message)

    def release(self, command):
        self.output.write_text("")
        result = subprocess.run(
            [sys.executable, ROOT / ".github/release.py", command],
            cwd=self.repo,
            env=self.env,
            text=True,
            capture_output=True,
            check=False,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        return result.stdout.strip()

    def merge(self):
        self.release("prepare")
        title, body = self.output.read_text().split("\ncommit-body<<EOF\n")
        self.commit(
            title.removeprefix("title=") + "\n\n" + body.removesuffix("\nEOF\n")
        )
        return {
            row["kit"]: row["version"] for row in json.loads(self.release("matrix"))
        }

    def publish(self, versions):
        for kit, version in versions.items():
            self.git("tag", f"{kit}@{version}")

    def change(self, kit, message, file=None):
        with (self.repo / kit / (file or f"{kit}-mixin.yaml")).open("a") as target:
            target.write(f"\n# {message}\n")
        self.commit(message)

    def test_initial_release_and_pending_merge(self):
        versions = self.merge()
        self.assertEqual(
            versions,
            {
                "fontconfig": "1.0.0",
                "blender": "5.2.5-0",
                "font-noto-sans-jp": "2.004-0",
                "font-montserrat": "9.000-0",
            },
        )
        self.release("prepare")
        self.assertEqual(self.output.read_text(), "")
        self.assertFalse(self.git("status", "--porcelain"))
        self.publish(versions)
        self.change("fontconfig", "docs: edit usage", "README.md")
        self.change(
            "blender", "chore: update checksum helper", "update-blender-checksum.sh"
        )
        self.assertEqual(self.release("preview"), "No kit changes to release.")

    def test_new_kit_and_multi_kit_commit(self):
        self.publish(self.merge())
        self.add_kit("another-kit")
        self.change("fontconfig", "fix: update setup")
        self.assertEqual(self.merge(), {"another-kit": "1.0.0", "fontconfig": "1.0.1"})

    def test_squash_message_at_title_limit(self):
        self.publish(self.merge())
        self.add_kit("claude-setup")
        self.add_kit("codex-setup")
        self.change("blender", "feat: add setup kits and update Blender")
        self.publish(self.merge())
        title = "chore(release): blender@5.2.5-1, claude-setup@1.0.0, codex-setup@1.0.0"
        self.assertEqual(len(title), 70)
        self.assertEqual(self.git("log", "-1", "--format=%B"), title)

        for kit in ("claude-setup", "codex-setup", "fontconfig"):
            self.change(kit, f"fix({kit}): adjust permissions")
        self.merge()
        tags = ["claude-setup@1.0.1", "codex-setup@1.0.1", "fontconfig@1.0.1"]
        self.assertEqual(len("chore(release): " + ", ".join(tags)), 71)
        self.assertEqual(
            self.git("log", "-1", "--format=%B"),
            "chore(release): publish 3 kits\n\n"
            "- claude-setup@1.0.1\n"
            "- codex-setup@1.0.1\n"
            "- fontconfig@1.0.1",
        )

    def test_independent_versions_and_history(self):
        self.publish(self.merge())
        self.change(
            "blender", "chore(deps): update build image", "blender-mixin.dockerfile"
        )
        self.change("fontconfig", "fix: rebuild font cache")
        preview = self.release("preview")
        self.assertFalse(self.git("status", "--porcelain"))
        self.assertIn("blender@5.2.5-1", preview)
        versions = self.merge()
        self.assertEqual(versions, {"fontconfig": "1.0.1", "blender": "5.2.5-1"})
        self.publish(versions)
        log = (self.repo / "fontconfig/CHANGELOG.md").read_text()
        self.assertIn("Rebuild font cache", log)
        self.assertIn("## 1.0.0", log)
        self.assertNotIn("build image", log)
        self.change("fontconfig", "feat(fontconfig): add font alias")
        path = self.repo / "blender/blender-mixin.yaml"
        path.write_text(path.read_text().replace("'5.2.5'", "'5.2.6'"))
        self.commit("chore(deps): update blender")
        versions = self.merge()
        self.assertEqual(versions, {"fontconfig": "1.1.0", "blender": "5.2.6-0"})
        self.publish(versions)
        self.change("fontconfig", "feat!: remove font alias")
        self.assertEqual(self.merge(), {"fontconfig": "2.0.0"})


class PublishKitTest(unittest.TestCase):
    def test_tag_lookup_errors(self):
        with tempfile.TemporaryDirectory() as directory:
            layout = Path(directory)
            digest = "sha256:" + "a" * 64
            (layout / "index.json").write_text(
                json.dumps({"manifests": [{"digest": digest}]})
            )
            skopeo = layout / "skopeo"
            skopeo.write_text("""#!/bin/sh
case "$1" in
  inspect) echo '{"annotations":{"org.opencontainers.image.version":"1.0.0"}}' ;;
  list-tags) echo "$LOOKUP_ERROR" >&2; exit 1 ;;
  copy) echo "$@" ;;
  *) exit 2 ;;
esac
""")
            skopeo.chmod(0o755)
            image = "ghcr.io/example/sbx-kit-fontconfig"
            for error, missing in [
                (
                    'level=fatal msg="Error listing repository tags: fetching tags list: name unknown"',
                    True,
                ),
                ("repository name not known to registry", True),
                ("NAME_UNKNOWN", True),
                ("fetching tags list: name unknown: name unknown", True),
                ("fetching tags list: unauthorized", False),
                ("dial tcp: lookup ghcr.io: no such host", False),
            ]:
                with self.subTest(error=error):
                    result = subprocess.run(
                        [
                            "bash",
                            ROOT / ".github/publish-kit.sh",
                            layout,
                            image,
                            "1.0.0",
                        ],
                        env={
                            **os.environ,
                            "PATH": f"{layout}:{os.environ['PATH']}",
                            "LOOKUP_ERROR": error,
                            "GITHUB_OUTPUT": str(layout / "output"),
                        },
                        capture_output=True,
                        text=True,
                        check=False,
                    )
                    if missing:
                        self.assertEqual(result.returncode, 0, result.stderr)
                        self.assertIn(f"docker://{image}@{digest}", result.stdout)
                    else:
                        self.assertNotEqual(result.returncode, 0)
                        self.assertIn(error, result.stderr)
                        self.assertEqual(result.stdout, "")


if __name__ == "__main__":
    unittest.main()
