FROM debian@sha256:ab3b3c8c5159eebfca4376430132d53c4d425f869c765ecbe47177a030da575d
ENV DEBIAN_FRONTEND=noninteractive
RUN rm /etc/apt/sources.list.d/debian.sources && \
    printf '%s\n' \
      'deb [check-valid-until=no] http://snapshot.debian.org/archive/debian/20261130T000000Z trixie main' \
      'deb [check-valid-until=no] http://snapshot.debian.org/archive/debian-security/20261130T000000Z trixie-security main' \
      > /etc/apt/sources.list && \
    apt-get update && apt-get install -y --no-install-recommends \
      python3 python3-tk xvfb xauth libpulse0 libnss3 libx11-6 libx11-xcb1 \
      libxcb1 libxcb-cursor0 libxkbcommon0 libglu1-mesa libvulkan1 \
      mesa-vulkan-drivers ca-certificates libxi6 libxrandr2 libxcursor1 libxinerama1 \
      libxtst6 libxrender1 libxcomposite1 libxdamage1 libxfixes3 libsm6 libice6 \
      libxcb-icccm4 libxcb-image0 libxcb-keysyms1 libxcb-randr0 libxcb-render-util0 \
      libxcb-xinerama0 libxcb-xinput0 libxcb-xkb1 libxkbcommon-x11-0 libasound2t64 scrot && \
    rm -r /var/lib/apt/lists/*
WORKDIR /input
