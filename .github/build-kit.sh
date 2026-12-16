#!/usr/bin/env bash
set -euo pipefail

kit=$1
image=$2
layout=$3
descriptor="$kit/$kit-mixin.yaml"
platforms=linux/amd64,linux/arm64
version=$(yq -r '.version' "$descriptor")
source_url=$(yq -er '.sourceUrl' "$descriptor")

if [[ $kit == blender ]]; then
  platforms=linux/amd64
fi

# Resolve the product version before BuildKit creates attestation subjects.
placeholder="\${{ kit.args.version }}"
if [[ $version == *"$placeholder"* ]]; then
  default=$(yq -r '.args.version.default' "$descriptor")
  version=${version/"$placeholder"/$default}
fi

if [[ ! $version =~ ^([0-9]+(\.[0-9]+)+)(-[0-9]+)?$ ]]; then
  echo "Unexpected kit version $version" >&2
  exit 1
fi

tags=(--tag "$image:$version")
if [[ $version == *-* ]]; then
  tags+=(--tag "$image:${version%-*}")
fi

docker buildx build --platform "$platforms" "${tags[@]}" \
  --annotation "index:org.opencontainers.image.documentation=$source_url/blob/$kit@$version/$kit/README.md" \
  --provenance=mode=max --sbom=true \
  --output "type=oci,tar=false,dest=$layout" \
  -f "$descriptor" "$kit"

echo "image=$image" >>"$GITHUB_OUTPUT"
echo "version=$version" >>"$GITHUB_OUTPUT"
