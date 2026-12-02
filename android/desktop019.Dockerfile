ARG BASE
FROM ${BASE}
RUN rm /etc/apt/sources.list.d/debian.sources && \
    printf '%s\n' 'deb [check-valid-until=no] http://snapshot.debian.org/archive/debian/20261130T000000Z trixie main' > /etc/apt/sources.list && \
    apt-get update && apt-get install -y --no-install-recommends python3 python3-tk xvfb xauth scrot openbox wmctrl xterm pcmanfm arandr pavucontrol alsa-utils fonts-dejavu-core && \
    rm -r /var/lib/apt/lists/*
