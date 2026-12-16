# syntax=docker/dockerfile:1
FROM --platform=$BUILDPLATFORM dhi.io/busybox:1.37.0-alpine AS build
ARG BLENDER_VERSION
ARG BLENDER_CHECKSUM
ARG TARGETARCH
RUN test "$TARGETARCH" = amd64

ADD --chmod=0644 --checksum=sha256:${BLENDER_CHECKSUM} \
    https://download.blender.org/release/Blender5.2/blender-${BLENDER_VERSION}-linux-x64.tar.xz /blender.tar.xz
RUN mkdir /tmp/blender \
 && tar -xJof /blender.tar.xz -C /tmp/blender --strip-components=1 \
 && test -x /tmp/blender/blender

FROM scratch
COPY --from=build --chown=0:0 /tmp/blender/ /opt/blender/
ENV PATH=/opt/blender:$PATH
