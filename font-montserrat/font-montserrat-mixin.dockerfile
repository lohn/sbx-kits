# syntax=docker/dockerfile:1
FROM --platform=$BUILDPLATFORM busybox:1.37.0 AS build
ARG FONT_VERSION
ARG FONT_CHECKSUM

ADD --checksum=sha256:${FONT_CHECKSUM} \
    https://github.com/JulietaUla/Montserrat/archive/refs/tags/v${FONT_VERSION}.zip /montserrat.zip
RUN mkdir /fonts \
 && unzip -qj /montserrat.zip "Montserrat-${FONT_VERSION}/fonts/otf/Montserrat-*.otf" \
      "Montserrat-${FONT_VERSION}/OFL.txt" -d /fonts \
 && mv /fonts/OFL.txt /fonts/LICENSE.txt \
 && chmod 0644 /fonts/LICENSE.txt /fonts/*.otf

FROM scratch
COPY --from=build /fonts/ /usr/local/share/fonts/montserrat/
