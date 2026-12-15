# syntax=docker/dockerfile:1
FROM --platform=$BUILDPLATFORM busybox:1.37.0 AS build
ARG FONT_VERSION
ARG FONT_CHECKSUM

ADD --checksum=sha256:${FONT_CHECKSUM} \
    https://github.com/notofonts/noto-cjk/releases/download/Sans${FONT_VERSION}/06_NotoSansCJKjp.zip /noto.zip
RUN mkdir /fonts \
 && unzip -qj /noto.zip NotoSansCJKjp-Regular.otf NotoSansCJKjp-Bold.otf LICENSE -d /fonts \
 && mv /fonts/LICENSE /fonts/LICENSE.txt \
 && chmod 0644 /fonts/LICENSE.txt /fonts/NotoSansCJKjp-Regular.otf /fonts/NotoSansCJKjp-Bold.otf

FROM scratch
COPY --from=build /fonts/ /usr/local/share/fonts/noto-sans-jp/

# Register the shorter CSS family name when Fontconfig scans the fonts.
COPY <<'EOF' /etc/fonts/conf.d/65-noto-sans-jp.conf
<?xml version="1.0"?>
<!DOCTYPE fontconfig SYSTEM "urn:fontconfig:fonts.dtd">
<fontconfig>
  <match target="scan">
    <test name="family"><string>Noto Sans CJK JP</string></test>
    <edit name="family" mode="append"><string>Noto Sans JP</string></edit>
  </match>
</fontconfig>
EOF
