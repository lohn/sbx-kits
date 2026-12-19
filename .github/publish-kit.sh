#!/usr/bin/env bash
set -euo pipefail

layout=$1
image=$2
version=$3
kit=${image##*/sbx-kit-}
source="oci:$layout:$version"
annotations=$(skopeo inspect --raw "$source" | jq -ce '.annotations')
if [[ $(jq -er '."org.opencontainers.image.version"' <<<"$annotations") != "$version" ]]; then
  echo "The built image does not match the requested version $version" >&2
  exit 1
fi

# A kit revision must describe the same upstream release as its provide.
if [[ $version == *-* ]]; then
  base=${version%-*}
  revision=${version##*-}
  jq -e --arg expected "$kit@$base" \
    '(."vnd.docker.sandbox.kit.descriptor" | fromjson).provides == [$expected]' \
    <<<"$annotations" >/dev/null || {
      echo "Expected $kit@$base in provides" >&2
      exit 1
    }
fi

# Only a missing repository is safe to treat as an empty tag list.
if tags=$(skopeo list-tags "docker://$image" 2>&1); then
  tags=$(jq -r '.Tags[]?' <<<"$tags")
elif [[ $tags == *'fetching tags list: name unknown'*
  || $tags == *'repository name not known to registry'*
  || $tags == *'NAME_UNKNOWN'* ]]; then
  tags=''
else
  echo "$tags" >&2
  exit 1
fi

if [[ $version == *-* ]]; then
  while read -r tag; do
    [[ $tag == "$base-"* ]] || continue
    number=${tag#"$base-"}
    if [[ $number =~ ^[0-9]+$ ]] && ((10#$number > 10#$revision)); then
      echo "Refusing to move $image:$base back from $tag to $version" >&2
      exit 1
    fi
  done <<<"$tags"
fi

aliases=$(python3 .github/image_tags.py "$kit" "$version" <<<"$tags")
echo "aliases=$aliases" >>"$GITHUB_OUTPUT"

# A retry after assigning the fixed tag must reuse the attested image.
if grep -Fxq "$version" <<<"$tags"; then
  digest=$(skopeo inspect --format '{{.Digest}}' "docker://$image:$version")
  gh attestation verify "oci://$image@$digest" \
    --repo "$GITHUB_REPOSITORY" --source-digest "$RELEASE_SHA" \
    --signer-workflow "$GITHUB_REPOSITORY/.github/workflows/release.yaml"
  echo "resume=true" >>"$GITHUB_OUTPUT"
  echo "digest=$digest" >>"$GITHUB_OUTPUT"
  exit 0
fi

# Upload the index by digest. Release tags are assigned only after signing.
digest=$(jq -er '[.manifests[].digest] | unique | select(length == 1) | .[0]' "$layout/index.json")
skopeo copy --all --preserve-digests "$source" "docker://$image@$digest"
echo "digest=$digest" >>"$GITHUB_OUTPUT"
