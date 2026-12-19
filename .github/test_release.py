"""Exercise release planning and publication without contacting a registry."""

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from urllib.error import HTTPError

import dockerhub
from image_tags import aliases

ROOT = Path(__file__).resolve().parents[1]


class ImageTagsTest(unittest.TestCase):
    def test_aliases(self):
        self.assertEqual(aliases("1.0.1", []), ["1.0", "1", "latest"])
        self.assertEqual(
            aliases("5.2.6-0", [], major_tag=False), ["5.2.6", "5.2", "latest"]
        )
        self.assertEqual(aliases("2.004-1", []), ["2.004", "2", "latest"])

    def test_older_release(self):
        self.assertEqual(aliases("1.0.9", ["1.0.10"]), [])
        self.assertEqual(aliases("1.0.9", ["1.1.0"]), ["1.0"])
        self.assertEqual(aliases("1.0.9", ["2.0.0"]), ["1.0", "1"])
        self.assertEqual(aliases("5.2.5-1", ["5.2.6-0"], major_tag=False), ["5.2.5"])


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
        (directory / f"{kit}.yaml").write_text(descriptor)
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
        with (self.repo / kit / (file or f"{kit}.yaml")).open("a") as target:
            target.write(f"\n# {message}\n")
        self.commit(message)

    def test_release_all_from_squashed_config_pr(self):
        self.publish(self.merge())
        config = self.repo / "blender/release.toml"
        with config.open("a") as target:
            target.write("major-tag = false\n")
        self.commit("ci: change image tags [release: all] (#123)")
        versions = self.merge()
        self.assertEqual(len(versions), 4)
        self.assertEqual(versions["fontconfig"], "1.0.1")
        self.assertEqual(versions["blender"], "5.2.5-1")
        self.publish(versions)
        self.assertEqual(self.release("preview"), "No kit changes to release.")

    def test_selected_releases_and_wrapping(self):
        self.publish(self.merge())
        for message, expected in [
            ("ci: rebuild [release: blender]", {"blender"}),
            (
                "ci: rebuild [release: blender,\n\nfontconfig]",
                {"blender", "fontconfig"},
            ),
            (
                "ci: rebuild [release: blender,\nfontconfig] (#42)",
                {"blender", "fontconfig"},
            ),
            (
                "ci: rebuild (#42)\n\n[release: font-montserrat,\n font-noto-sans-jp]",
                {"font-montserrat", "font-noto-sans-jp"},
            ),
            (
                "ci: rebuild (#42)\n\n[release: all]",
                {"blender", "fontconfig", "font-montserrat", "font-noto-sans-jp"},
            ),
        ]:
            with self.subTest(message=message):
                self.git("commit", "--allow-empty", "-qm", message)
                versions = self.merge()
                self.assertEqual(set(versions), expected)
                self.publish(versions)
                self.assertEqual(self.release("preview"), "No kit changes to release.")

    def test_release_all_kits(self):
        self.publish(self.merge())
        self.git(
            "commit",
            "--allow-empty",
            "-qm",
            "docs: example\n\nchore: release all kits\nExample: [release: all]",
        )
        self.assertEqual(self.release("preview"), "No kit changes to release.")
        self.git("commit", "--allow-empty", "-qm", "chore: release all kits")
        self.change("fontconfig", "feat: add configuration")
        versions = self.merge()
        self.assertEqual(
            versions,
            {
                "fontconfig": "1.1.0",
                "blender": "5.2.5-1",
                "font-noto-sans-jp": "2.004-1",
                "font-montserrat": "9.000-1",
            },
        )
        self.publish(versions)
        self.assertEqual(self.release("preview"), "No kit changes to release.")
        self.git("commit", "--allow-empty", "-qm", "chore: release all kits (#42)")
        self.assertEqual(self.merge()["fontconfig"], "1.1.1")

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
            "blender", "chore(deps): update build image", "blender.dockerfile"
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
        path = self.repo / "blender/blender.yaml"
        path.write_text(path.read_text().replace("'5.2.5'", "'5.2.6'"))
        self.commit("chore(deps): update blender")
        versions = self.merge()
        self.assertEqual(versions, {"fontconfig": "1.1.0", "blender": "5.2.6-0"})
        self.publish(versions)
        self.change("fontconfig", "feat!: remove font alias")
        self.assertEqual(self.merge(), {"fontconfig": "2.0.0"})


class DockerHubTest(unittest.TestCase):
    def test_kit_overviews(self):
        for config in ROOT.glob("*/release.toml"):
            path = config.parent / f"{config.parent.name}.yaml"
            kit = path.parent.name
            with self.subTest(kit=kit):
                fields = dockerhub.metadata(path)
                self.assertTrue(fields["description"])
                readme = fields["full_description"]
                self.assertIn(f"docker.io/lohn/sbx-kit-{kit}:", readme)
                self.assertIn(
                    "[View lohn/sbx-kits on GitHub](https://github.com/lohn/sbx-kits)",
                    readme,
                )
                self.assertNotIn("](../", readme)
                badges = [line for line in readme.splitlines() if line.startswith("[![")]
                self.assertEqual(len(badges), 1)
                self.assertEqual(badges[0].count("[!["), 2)

    @patch("dockerhub.request")
    def test_prepare_never_publishes_metadata(self, request):
        args = ("example", "token", "test")
        request.return_value = {"is_private": False}
        dockerhub.prepare(*args)
        request.assert_called_once_with(
            "GET", "namespaces/example/repositories/sbx-kit-test", "token"
        )
        request.side_effect = [HTTPError("", 404, "missing", {}, None), {}]
        dockerhub.prepare(*args)
        request.assert_called_with(
            "POST",
            "namespaces/example/repositories",
            "token",
            {"namespace": "example", "name": "sbx-kit-test", "is_private": False},
        )
        request.side_effect = HTTPError("", 403, "denied", {}, None)
        with self.assertRaises(HTTPError):
            dockerhub.prepare(*args)

    @patch("dockerhub.request")
    def test_sync_only_updates_changed_public_repositories(self, request):
        fields = {"description": "Test", "full_description": "# Test"}
        args = ("example", "token", "test", fields)
        request.return_value = {"is_private": True}
        with self.assertRaises(ValueError):
            dockerhub.sync(*args)
        request.return_value = {"is_private": False, **fields}
        dockerhub.sync(*args)
        self.assertEqual(request.call_count, 2)
        request.return_value["full_description"] = "Old"
        dockerhub.sync(*args)
        request.assert_called_with(
            "PATCH", "repositories/example/sbx-kit-test", "token", fields
        )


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
            image = "docker.io/example/sbx-kit-fontconfig"
            for error, missing in [
                (
                    'level=fatal msg="Error listing repository tags: fetching tags list: name unknown"',
                    True,
                ),
                ("repository name not known to registry", True),
                ("NAME_UNKNOWN", True),
                ("fetching tags list: name unknown: name unknown", True),
                ("fetching tags list: unauthorized", False),
                ("dial tcp: lookup docker.io: no such host", False),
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
