# syntax=docker/dockerfile:1
FROM --platform=$BUILDPLATFORM busybox:1.37.0 AS build
ARG FONT_VERSION
ARG FONT_CHECKSUM

ADD --checksum=sha256:${FONT_CHECKSUM} \
    https://github.com/notofonts/noto-cjk/releases/download/Sans${FONT_VERSION}/07_NotoSansCJKkr.zip /noto.zip
RUN mkdir /fonts \
 && unzip -qj /noto.zip NotoSansCJKkr-Regular.otf NotoSansCJKkr-Bold.otf LICENSE -d /fonts \
 && mv /fonts/LICENSE /fonts/LICENSE.txt \
 && chmod 0644 /fonts/LICENSE.txt /fonts/NotoSansCJKkr-Regular.otf /fonts/NotoSansCJKkr-Bold.otf

FROM scratch
COPY --from=build /fonts/ /usr/local/share/fonts/noto-sans-kr/

# Register the shorter CSS family name when Fontconfig scans the fonts.
COPY <<'EOF' /etc/fonts/conf.d/65-noto-sans-kr.conf
<?xml version="1.0"?>
<!DOCTYPE fontconfig SYSTEM "urn:fontconfig:fonts.dtd">
<fontconfig>
  <match target="scan">
    <test name="family"><string>Noto Sans CJK KR</string></test>
    <edit name="family" mode="append"><string>Noto Sans KR</string></edit>
  </match>
</fontconfig>
EOF
