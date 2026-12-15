# syntax=docker/dockerfile:1
# This overlay contains only Blender. The install hook in blender-mixin.yaml
# installs the X11 and OpenGL libraries in the workload with apt.
FROM debian:trixie-slim AS build
ARG BLENDER_VERSION
ARG TARGETARCH
RUN apt-get update \
 && apt-get install -y --no-install-recommends ca-certificates curl xz-utils

# This build uses the official Linux x64 archive.
RUN <<'EOF'
set -eux
case "$TARGETARCH" in
  amd64) platform=linux-x64 ;;
  *) echo "unsupported TARGETARCH: $TARGETARCH" >&2; exit 1 ;;
esac
tarball="blender-${BLENDER_VERSION}-${platform}.tar.xz"
release="https://download.blender.org/release/Blender${BLENDER_VERSION%.*}"
cd /tmp
curl -fsSLO "$release/$tarball"
curl -fsSL "$release/blender-${BLENDER_VERSION}.sha256" \
  | awk -v f="$tarball" '$2 == f' \
  | sha256sum -c -
mkdir -p /out/opt/blender
tar -xJf "$tarball" -C /out/opt/blender --strip-components=1 --no-same-owner
rm "$tarball"
EOF

FROM scratch
COPY --from=build /out /
ENV PATH=/opt/blender:$PATH
