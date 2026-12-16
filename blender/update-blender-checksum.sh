#!/usr/bin/env bash
set -euo pipefail

descriptor=blender/blender-mixin.yaml
version=$(yq -er '.args.version.default' "$descriptor")
if [[ ! $version =~ ^5\.2\.[0-9]+$ ]]; then
  echo "Expected a Blender 5.2 LTS version, got $version" >&2
  exit 1
fi

archive="blender-$version-linux-x64.tar.xz"
checksum=$(
  curl -fsSL --retry 3 --max-time 30 "https://download.blender.org/release/Blender5.2/blender-$version.sha256" \
    | awk -v archive="$archive" '$2 == archive { print $1 }'
)
if [[ ! $checksum =~ ^[a-f0-9]{64}$ ]]; then
  echo "Expected one SHA-256 checksum for $archive" >&2
  exit 1
fi

# Replace only the digest so the YAML keeps its formatting.
current=$(yq -er '.args.checksum.default | select(test("^[a-f0-9]{64}$"))' "$descriptor")
sed -i "s/$current/$checksum/" "$descriptor"
