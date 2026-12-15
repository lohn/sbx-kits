# syntax=docker/dockerfile:1
FROM --platform=$BUILDPLATFORM busybox:1.37.0 AS build
ARG FONT_VERSION
ARG FONT_CHECKSUM

ADD --checksum=sha256:${FONT_CHECKSUM} \
    https://github.com/IBM/plex/releases/download/%40ibm%2Fplex-sans%40${FONT_VERSION}/ibm-plex-sans.zip /plex.zip
RUN mkdir /fonts \
 && unzip -qj /plex.zip 'ibm-plex-sans/fonts/complete/ttf/*.ttf' ibm-plex-sans/LICENSE.txt -d /fonts \
 && chmod 0644 /fonts/LICENSE.txt /fonts/*.ttf

FROM scratch
COPY --from=build /fonts/ /usr/local/share/fonts/ibm-plex-sans/
