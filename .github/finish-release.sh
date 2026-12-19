#!/usr/bin/env bash
set -euo pipefail

tag="$KIT@$VERSION"
source="docker://$IMAGE@$DIGEST"
if [[ $RESUME != true ]]; then
  skopeo copy --all --preserve-digests "$source" "docker://$IMAGE:$VERSION"
fi
read -ra image_tags <<<"$ALIASES"
for alias in "${image_tags[@]}"; do
  skopeo copy --all --preserve-digests "$source" "docker://$IMAGE:$alias"
done

# An existing release must point to the same merge commit.
if gh release view "$tag" --json tagName >/dev/null 2>&1; then
  test "$(gh api "repos/$GITHUB_REPOSITORY/commits/$tag" --jq .sha)" = "$RELEASE_SHA"
  exit 0
fi

notes="$RUNNER_TEMP/release.md"
awk 'NR == 1 { next } /^## / { exit } { print }' "$KIT/CHANGELOG.md" >"$notes"
printf '\nImage %s:%s\n\nDigest %s\n' "$IMAGE" "$VERSION" "$DIGEST" >>"$notes"
# GitHub creates the kit's Git tag at the merged commit with the release.
gh release create "$tag" --target "$RELEASE_SHA" --title "$tag" --latest=false --notes-file "$notes"
