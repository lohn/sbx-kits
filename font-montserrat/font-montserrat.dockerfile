# syntax=docker/dockerfile:1@sha256:572cebbc2b15e6f84c077742952674889cb63cd5e9b80abdffcbe587b6f19183
FROM --platform=$BUILDPLATFORM dhi.io/busybox:1.37.0-alpine@sha256:d6b4b4f814b21ee252a35cc5215f8c2ff893a009e6a6e6a85941531a6863ddae AS build
ARG FONT_VERSION
ARG FONT_CHECKSUM

ADD --chmod=0644 --checksum=sha256:${FONT_CHECKSUM} \
    https://github.com/JulietaUla/Montserrat/archive/refs/tags/v${FONT_VERSION}.zip /montserrat.zip
RUN mkdir /tmp/fonts \
 && unzip -qj /montserrat.zip "Montserrat-${FONT_VERSION}/fonts/otf/Montserrat-*.otf" \
      "Montserrat-${FONT_VERSION}/OFL.txt" -d /tmp/fonts \
 && mv /tmp/fonts/OFL.txt /tmp/fonts/LICENSE.txt \
 && chmod 0644 /tmp/fonts/LICENSE.txt /tmp/fonts/*.otf

FROM scratch
COPY --from=build --chown=0:0 /tmp/fonts/ /usr/local/share/fonts/montserrat/
