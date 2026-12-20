# syntax=docker/dockerfile:1@sha256:572cebbc2b15e6f84c077742952674889cb63cd5e9b80abdffcbe587b6f19183
FROM --platform=$BUILDPLATFORM dhi.io/busybox:1.37.0-alpine@sha256:391cbc40df21c14113570ef819c1166c79f9cab4bd929fdb68817e8ac6e8f1e2 AS build
ARG FONT_VERSION
ARG FONT_CHECKSUM

ADD --chmod=0644 --checksum=sha256:${FONT_CHECKSUM} \
    https://github.com/notofonts/noto-cjk/releases/download/Sans${FONT_VERSION}/06_NotoSansCJKjp.zip /noto.zip
RUN mkdir /tmp/fonts \
 && unzip -qj /noto.zip NotoSansCJKjp-Regular.otf NotoSansCJKjp-Bold.otf LICENSE -d /tmp/fonts \
 && mv /tmp/fonts/LICENSE /tmp/fonts/LICENSE.txt \
 && chmod 0644 /tmp/fonts/LICENSE.txt /tmp/fonts/NotoSansCJKjp-Regular.otf /tmp/fonts/NotoSansCJKjp-Bold.otf

FROM scratch
COPY --from=build --chown=0:0 /tmp/fonts/ /usr/local/share/fonts/noto-sans-jp/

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
