# syntax=docker/dockerfile:1@sha256:572cebbc2b15e6f84c077742952674889cb63cd5e9b80abdffcbe587b6f19183
FROM --platform=$BUILDPLATFORM dhi.io/busybox:1.37.0-alpine@sha256:b695c7818237df2de1d7d34c510eb3bde51e1041371e1f050d8e77c11b28ffce AS build
ARG FONT_VERSION
ARG FONT_CHECKSUM

ADD --chmod=0644 --checksum=sha256:${FONT_CHECKSUM} \
    https://github.com/IBM/plex/releases/download/%40ibm%2Fplex-mono%40${FONT_VERSION}/ibm-plex-mono.zip /plex.zip
RUN mkdir /tmp/fonts \
 && unzip -qj /plex.zip 'ibm-plex-mono/fonts/complete/ttf/*.ttf' ibm-plex-mono/LICENSE.txt -d /tmp/fonts \
 && chmod 0644 /tmp/fonts/LICENSE.txt /tmp/fonts/*.ttf

FROM scratch
COPY --from=build --chown=0:0 /tmp/fonts/ /usr/local/share/fonts/ibm-plex-mono/
