# syntax=docker/dockerfile:1@sha256:572cebbc2b15e6f84c077742952674889cb63cd5e9b80abdffcbe587b6f19183
FROM --platform=$BUILDPLATFORM dhi.io/busybox:1.37.0-alpine@sha256:b695c7818237df2de1d7d34c510eb3bde51e1041371e1f050d8e77c11b28ffce AS build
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
