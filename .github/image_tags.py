"""Select Docker Hub aliases that can advance to this release."""

import re
import sys
import tomllib
from pathlib import Path


def aliases(version, existing, major_tag=True):
    base = version.partition("-")[0]
    major, minor, *_ = base.split(".")
    candidates = [f"{major}.{minor}"]
    if base != version and base not in candidates:
        candidates.insert(0, base)
    if major_tag:
        candidates.append(major)
    candidates.append("latest")

    # Only fixed release tags establish a version, never moving aliases.
    pattern = r"\d+(?:\.\d+)+-\d+" if "-" in version else r"\d+\.\d+\.\d+"

    def key(tag):
        base, _, revision = tag.partition("-")
        return tuple(map(int, base.split("."))), int(revision or 0)

    current = key(version)
    newer = [t for t in existing if re.fullmatch(pattern, t) and key(t) > current]
    return [
        alias
        for alias in candidates
        if not any(
            t.partition("-")[0] == alias
            or t.startswith(alias + ".")
            or alias == "latest"
            for t in newer
        )
    ]


if __name__ == "__main__":
    kit, version = sys.argv[1:]
    config = tomllib.loads(Path(kit, "release.toml").read_text())
    print(
        *aliases(version, sys.stdin.read().splitlines(), config.get("major-tag", True))
    )
