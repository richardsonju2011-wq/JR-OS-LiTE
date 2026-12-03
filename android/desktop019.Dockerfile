ARG BASE
FROM ${BASE}
ARG TEST_UID=1000
ARG TEST_GID=1000
RUN groupadd -g ${TEST_GID} jr-test && useradd -u ${TEST_UID} -g ${TEST_GID} -m jr-test
RUN rm /etc/apt/sources.list.d/debian.sources && \
    printf '%s\n' 'deb [check-valid-until=no] http://snapshot.debian.org/archive/debian/20261130T000000Z trixie main' > /etc/apt/sources.list && \
    apt-get update && apt-get install -y --no-install-recommends python3 python3-tk python3-dbus python3-gi dbus-daemon xvfb xauth scrot x11-utils openbox wmctrl xterm pcmanfm arandr pavucontrol alsa-utils fonts-dejavu-core && \
    rm -r /var/lib/apt/lists/*
COPY debian/openbox-theme/themerc /usr/share/themes/JR/openbox-3/themerc
COPY debian/configure-openbox.py /tmp/configure-openbox.py
RUN python3 /tmp/configure-openbox.py
