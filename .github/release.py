"""Prepare kit releases on main and identify the releases in a merged PR."""

import argparse
import json
import os
import re
import subprocess
import sys
import tomllib
from pathlib import Path

PLACEHOLDER = "${{ kit.args.version }}"
SEMVER = r"(?:0|[1-9][0-9]*)(?:\.(?:0|[1-9][0-9]*)){2}"
UPSTREAM = r"[0-9]+(?:\.[0-9]+)+"


def run(*args, stdin=None):
    return subprocess.run(
        args, text=True, input=stdin, stdout=subprocess.PIPE, check=True
    ).stdout.strip()


def kits():
    names = {p.parent.name for p in Path(".").glob("*/*.yaml") if p.stem == p.parent.name}
    names.update(p.parent.name for p in Path(".").glob("*/release.toml"))
    for name in sorted(names):
        if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", name):
            raise ValueError(f"Invalid kit directory: {name}")
        config = Path(name, "release.toml")
        strategy = tomllib.loads(config.read_text())["versioning-strategy"]
        descriptor = Path(name, f"{name}.yaml")
        data = json.loads(run("yq", "-o=json", ".", descriptor))
        version = data["version"]
        if strategy == "upstream-revision":
            upstream = data["args"]["version"]["default"]
            if not re.fullmatch(UPSTREAM, upstream) or not re.fullmatch(
                re.escape(PLACEHOLDER) + r"-[0-9]+", version
            ):
                raise ValueError(
                    f"Invalid upstream version or revision in {descriptor}"
                )
            version = version.replace(PLACEHOLDER, upstream)
        elif strategy != "semver" or not re.fullmatch(SEMVER, version):
            raise ValueError(f"Invalid strategy or version in {descriptor}")
        yield name, strategy, descriptor, version


def cliff(*args, stdin=None):
    return run(
        "git-cliff",
        "--offline",
        "--no-exec",
        "--config",
        "cliff.toml",
        *args,
        stdin=stdin,
    )


def next_version(name, strategy, current, previous, context):
    if not previous:
        return current
    if strategy == "semver":
        if not re.fullmatch(SEMVER, previous):
            raise ValueError(f"Invalid previous version for {name}: {previous}")
        bumped = cliff("--from-context", "-", "--bumped-version", stdin=context)
        version = bumped.removeprefix(f"{name}@")
        if not re.fullmatch(SEMVER, version):
            raise ValueError(f"Unexpected git-cliff version: {bumped}")
        return version

    if not re.fullmatch(UPSTREAM + r"-[0-9]+", previous):
        raise ValueError(f"Invalid upstream tag for {name}: {previous}")
    base, revision = previous.split("-")
    upstream = current.split("-")[0]
    if base == upstream:
        return f"{base}-{int(revision) + 1}"
    if tuple(map(int, upstream.split("."))) <= tuple(map(int, base.split("."))):
        raise ValueError(f"{name}: upstream version went from {base} to {upstream}")
    return f"{upstream}-0"


def release_message(tags):
    """Use the PR title as the squash subject and list overflow in the body."""
    title = "chore(release): " + ", ".join(tags)
    if len(title) <= 70:
        return title, ""
    count = len(tags)
    noun = "kit" if count == 1 else "kits"
    body = "\n".join(f"- {tag}" for tag in tags)
    return f"chore(release): publish {count} {noun}", body


def release_requested(name, revision_range):
    """Read each original message separately, preserving wrapped directives."""
    messages = run(
        "git",
        "log",
        "--format=%B",
        "-z",
        "--grep=^chore: release all kits",
        r"--grep=\[release:",
        revision_range,
    )
    for message in messages.split("\0"):
        title = message.partition("\n\n")[0]
        title = " ".join(title.splitlines())
        if re.fullmatch(r"chore: release all kits(?: \(#\d+\))?", title):
            return True
        # A title suffix or a standalone body line can span multiple lines.
        for match in re.finditer(
            r"(?:\A.* |^[ \t]*)\[release:\s*([a-z0-9-]+(?:\s*,\s*[a-z0-9-]+)*)\s*\]"
            r"(?: \(#\d+\))?[ \t]*$",
            message,
            re.MULTILINE,
        ):
            targets = [target.strip() for target in match[1].split(",")]
            if targets == ["all"] or name in targets:
                return True
    return False


def prepare(write):
    """Use the kit tag as a boundary even when many tags share one commit."""
    changes = {}
    notes = []
    tags = []
    for name, strategy, descriptor, current in kits():
        log = Path(name, "CHANGELOG.md")
        history = log.read_text() if log.exists() else ""
        tag = run(
            "git",
            "describe",
            "--tags",
            "--always",
            "--abbrev=0",
            "--match",
            f"{name}@[0-9]*",
        )
        previous = tag.partition("@")[2]
        # The release PR merge also pushes to main, before publication finishes.
        if history and not history.startswith(f"## {previous}\n"):
            print(
                f"{name}: awaiting publication of {history.splitlines()[0]}",
                file=sys.stderr,
            )
            continue
        args = [
            "--include-path",
            f"{name}/**",
            "--tag-pattern",
            f"^{name}@",
            "--use-branch-tags",
            "--unreleased",
        ]
        for path in (
            "README.md",
            "CHANGELOG.md",
            "release.toml",
            f"update-{name}-checksum.sh",
        ):
            args.extend(["--exclude-path", f"{name}/{path}"])
        if previous:
            args.append(f"{tag}..HEAD")
        context = cliff("--context", *args)
        releases = json.loads(context)
        if not releases or not releases[0]["commits"]:
            if not release_requested(name, f"{tag}..HEAD" if previous else "HEAD"):
                continue
            context = cliff("--context", "--with-commit", "chore: rebuild kit", *args)
            releases = json.loads(context)
        release = releases[0]
        if previous and (release.get("previous") or {}).get("version") != tag:
            raise ValueError(f"{name}: git-cliff did not resolve {tag}")
        version = next_version(name, strategy, current, previous, context)
        release["version"] = version
        entry = cliff("--from-context", "-", stdin=json.dumps([release]))
        if not entry.startswith(f"## {version}\n"):
            raise ValueError(f"Unexpected changelog header for {name}")
        value = (
            version
            if strategy == "semver"
            else PLACEHOLDER + "-" + version.split("-")[1]
        )
        updated, count = re.subn(
            r"^version: .+$",
            f"version: '{value}'",
            descriptor.read_text(),
            flags=re.MULTILINE,
        )
        if count != 1:
            raise ValueError(f"Expected one version field in {descriptor}")
        changes[descriptor] = updated
        changes[log] = (entry + "\n\n" + history).rstrip() + "\n"
        tag = f"{name}@{version}"
        tags.append(tag)
        notes.append(entry.replace(f"## {version}", f"## {tag}", 1))
    if write:
        for path, content in changes.items():
            path.write_text(content)
        if tags and "GITHUB_OUTPUT" in os.environ:
            title, body = release_message(tags)
            with open(os.environ["GITHUB_OUTPUT"], "a") as output:
                print(f"title={title}", file=output)
                print(f"commit-body<<EOF\n{body}\nEOF", file=output)
    print("\n\n".join(notes) or "No kit changes to release.")


def published_changes():
    """Read only the changelogs added or updated by this merge."""
    paths = run(
        "git",
        "diff",
        "--name-only",
        "--diff-filter=AM",
        "HEAD^1",
        "HEAD",
        "--",
        "*/CHANGELOG.md",
    ).splitlines()
    matrix = []
    for name, _, _, version in kits():
        log = Path(name, "CHANGELOG.md")
        if str(log) not in paths:
            continue
        if not log.read_text().startswith(f"## {version}\n"):
            raise ValueError(f"{log} does not match the descriptor version {version}")
        matrix.append({"kit": name, "version": version})
    if not matrix or len(paths) != len(matrix):
        raise ValueError("Expected a changelog for each released kit")
    print(json.dumps(matrix))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["preview", "prepare", "matrix"])
    args = parser.parse_args()
    if args.command == "matrix":
        published_changes()
    else:
        prepare(args.command == "prepare")
